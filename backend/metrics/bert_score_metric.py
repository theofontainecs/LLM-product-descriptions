"""BERTScore Metric.

Implements BERTScore calculation for translation quality evaluation.
"""

from bert_score import score as bert_score_score
from logging_config import get_logger

logger = get_logger(__name__)


class BERTScoreMetric:
    """Class for computing BERTScore."""

    def __init__(self):
        """Initialize BERTScoreMetric class."""
        self.lang_mapping = {
            "english": "en",
            "french": "fr",
            "german": "de",
            "spanish": "es",
            "italian": "it",
            "japanese": "ja",
            "korean": "ko",
            "chinese": "zh",
            "portuguese": "pt",
            "dutch": "nl",
            "russian": "ru",
            "arabic": "ar",
        }

    def _map_language_code(self, lang: str) -> str:
        """Map language names to BERTScore-compatible codes."""
        lang_lower = lang.lower().strip()
        return self.lang_mapping.get(lang_lower, lang_lower)

    def compute_score(self, reference: str, hypothesis: str, trg_lang: str) -> float:
        """Compute BERTScore between reference and hypothesis.

        Args:
            reference: Reference translation (existing translation)
            hypothesis: Hypothesis translation (new translation)
            trg_lang: Target language (e.g., "fr", "en", "japanese", "korean")

        Returns:
            BERTScore F1 (0-1), -1 for empty inputs, -2 for errors.
        """
        if not reference or not hypothesis:
            return -1

        try:
            # Map language to proper code
            mapped_lang = self._map_language_code(trg_lang)

            P, R, F1 = bert_score_score([hypothesis], [reference], lang=mapped_lang)
            return round(F1.mean().item(), 4)

        except Exception as e:
            # Fallback to English if language not supported
            try:
                P, R, F1 = bert_score_score([hypothesis], [reference], lang="en")
                return round(F1.mean().item(), 4)
            except Exception as fallback_e:
                logger.error(
                    f"BERTScore computation failed: {str(e)}, fallback also failed: {str(fallback_e)}"
                )
                return -2
