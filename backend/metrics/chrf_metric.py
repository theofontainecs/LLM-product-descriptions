"""CHRF++ Score Metric.

Implements CHRF++ score calculation for translation quality evaluation.
"""

from logging_config import get_logger
from sacrebleu.metrics import CHRF

logger = get_logger(__name__)


class CHRFMetric:
    """Class for computing CHRF++ scores."""

    def __init__(self):
        """Initialize CHRFMetric class."""
        pass

    def compute_score(self, reference: str, hypothesis: str) -> float:
        """Compute CHRF++ score between reference and hypothesis.

        Args:
            reference: Reference translation (existing translation)
            hypothesis: Hypothesis translation (new translation)

        Returns:
            CHRF++ score (0-100), -1 for empty inputs, -2 for errors
        """
        if not reference or not hypothesis:
            return -1

        try:
            chrf = CHRF(
                word_order=0
            )  # Character n-grams only to preserve meaning over Korean and Japanese
            score = chrf.corpus_score([hypothesis], [[reference]])
            return round(score.score, 2)

        except Exception as e:
            logger.error(f"CHRF++ computation failed: {str(e)}")
            return -2
