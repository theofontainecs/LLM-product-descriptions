"""Translation Metrics Module.

Provides individual metric classes and a unified interface for computing
translation quality metrics including BLEU, CHRF++, BERTScore, and LLM-based judgment.
Includes parallel processing capability.
"""

from .bert_score_metric import BERTScoreMetric
from .bleu_metric import BLEUMetric
from .chrf_metric import CHRFMetric
from .llm_judge_metrics import add_llm_judge_metrics_to_dataframe
from .parallel_metric_calculator import add_parallel_metrics_to_dataframe

__all__ = [
    "BLEUMetric",
    "CHRFMetric",
    "BERTScoreMetric",
    "add_parallel_metrics_to_dataframe",
    "add_llm_judge_metrics_to_dataframe",
]
