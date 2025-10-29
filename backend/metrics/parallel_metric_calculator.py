"""Parallel metric calculator for translation evaluation tasks."""

from functools import partial
import multiprocessing as mp
from typing import Any

from logging_config import get_logger
import pandas as pd
from tqdm import tqdm

from .bert_score_metric import BERTScoreMetric
from .bleu_metric import BLEUMetric
from .chrf_metric import CHRFMetric

logger = get_logger(__name__)
mp.set_start_method("spawn", force=True)


def _initialize_worker():
    """Initialize worker process with metric instances."""
    global _worker_bleu, _worker_chrf, _worker_bert
    _worker_bleu = BLEUMetric()
    _worker_chrf = CHRFMetric()
    _worker_bert = BERTScoreMetric()


def _compute_metrics_for_row(
    row_data: tuple[int, dict[str, Any]], metrics_config: dict[str, bool]
) -> tuple[int, dict[str, float]]:
    """Compute metrics for a single row in a worker process."""
    try:
        idx, row = row_data

        # Extract data from row
        new_translation = str(row.get("model_translation", "")).strip()
        existing_translation = str(row.get("reference_translation", "")).strip()
        target_lang = str(row.get("target_language", "")).strip()

        # Initialize metrics dictionary
        metrics = {
            "bleu_score": 0.0,
            "chrfpp_score": 0.0,
            "bert_score": 0.0,
            "has_reference": False,
        }

        # Check if we have reference translation
        has_reference = bool(existing_translation and new_translation)
        metrics["has_reference"] = has_reference

        # Only compute metrics if we have a new translation
        if new_translation and target_lang and has_reference:
            # Compute BLEU score
            if metrics_config.get("enable_bleu", True):
                metrics["bleu_score"] = _worker_bleu.compute_score(
                    existing_translation, new_translation, target_lang
                )

            # Compute CHRF++ score
            if metrics_config.get("enable_chrf", True):
                metrics["chrfpp_score"] = _worker_chrf.compute_score(
                    existing_translation, new_translation
                )

            # Compute BERTScore
            if metrics_config.get("enable_bert_score", True):
                metrics["bert_score"] = _worker_bert.compute_score(
                    existing_translation, new_translation, target_lang
                )

        return idx, metrics

    except Exception as e:
        logger.error(f"Error computing metrics for row {idx}: {str(e)}")
        return idx, {
            "bleu_score": -2,
            "chrfpp_score": -2,
            "bert_score": -2,
            "has_reference": False,
        }


def add_parallel_metrics_to_dataframe(
    df: pd.DataFrame, max_workers: int | None = None
) -> pd.DataFrame:
    """Add metrics to DataFrame using parallel processing.

    Args:
        df: DataFrame with translation data
        max_workers: Number of worker processes (None = auto-detect from config)

    Returns:
        DataFrame with added metric columns
    """
    if max_workers is None:
        # Get max_workers from config
        try:
            from utils import LLMApiConfigManager

            llm_api_config_manager = LLMApiConfigManager()
            metrics_config = llm_api_config_manager.get_metrics_config()
            max_workers = metrics_config.get("max_workers", mp.cpu_count())
        except Exception:
            max_workers = mp.cpu_count()

    # Load metrics configuration
    try:
        from utils import LLMApiConfigManager

        llm_api_config_manager = LLMApiConfigManager()
        metrics_config = llm_api_config_manager.get_metrics_config()
    except Exception:
        metrics_config = {
            "enable_bleu": True,
            "enable_chrf": True,
            "enable_bert_score": True,
        }

    logger.info(
        f"Starting parallel metrics computation for {len(df)} rows with {max_workers} workers"
    )

    # Initialize metric columns
    df["bleu_score"] = 0.0
    df["chrf_score"] = 0.0
    df["bert_score"] = 0.0
    df["has_reference"] = False

    if len(df) == 0:
        return df

    # Prepare data for parallel processing
    row_data = [(idx, row.to_dict()) for idx, row in df.iterrows()]

    # Create partial function with metrics config
    compute_func = partial(_compute_metrics_for_row, metrics_config=metrics_config)

    # Process in parallel
    try:
        with mp.Pool(processes=max_workers, initializer=_initialize_worker) as pool:
            # Use tqdm with pool.imap for progress tracking
            results = list(
                tqdm(
                    pool.imap(compute_func, row_data),
                    total=len(row_data),
                    desc="Computing metrics (parallel)",
                    unit="rows",
                )
            )

    except Exception as e:
        logger.error(f"Parallel processing failed: {str(e)}")

    # Update DataFrame with results
    computed_count = 0
    total_with_reference = 0

    for idx, metrics in results:
        df.loc[idx, "bleu_score"] = metrics.get("bleu_score", 0.0)
        df.loc[idx, "chrf_score"] = metrics.get("chrfpp_score", 0.0)
        df.loc[idx, "bert_score"] = metrics.get("bert_score", 0.0)
        df.loc[idx, "has_reference"] = metrics.get("has_reference", False)

        if metrics.get("has_reference", False):
            total_with_reference += 1
            if metrics.get("bleu_score", 0) > 0:  # At least one metric was computed
                computed_count += 1

    # Log summary
    logger.info("Parallel metrics computation completed:")
    logger.info(
        f"  Reference-based metrics: {computed_count}/{total_with_reference} rows"
    )

    return df
