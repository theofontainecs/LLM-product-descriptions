"""BLEU Score Metric.

Implements BLEU score calculation for translation quality evaluation.
"""

from logging_config import get_logger
from sacrebleu.metrics import BLEU

logger = get_logger(__name__)


class BLEUMetric:
    """Class for computing BLEU scores."""

    def __init__(self):
        """Initialize BLEUMetric class."""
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
        """Map language names to BLEU-compatible codes."""
        lang_lower = lang.lower().strip()
        return self.lang_mapping.get(lang_lower, lang_lower)

    def compute_score(self, reference: str, hypothesis: str, trg_lang: str) -> float:
        """Compute BLEU score between reference and hypothesis.

        Args:
            reference: Reference translation (existing translation)
            hypothesis: Hypothesis translation (new translation)
            trg_lang: Target language (e.g., "fr", "en", "japanese", "korean")

        Returns:
            BLEU score (0-100), -1 for empty inputs, -2 for errors.
        """
        if not reference or not hypothesis:
            return -1

        try:
            # Map language to proper code
            mapped_lang = self._map_language_code(trg_lang)

            # Try with mapped language first
            try:
                bleu = BLEU(trg_lang=mapped_lang)
                score = bleu.corpus_score([hypothesis], [[reference]])
                return round(score.score, 2)
            except Exception:
                # Fallback to language-agnostic BLEU if specific language fails
                bleu = BLEU()
                score = bleu.corpus_score([hypothesis], [[reference]])
                return round(score.score, 2)

        except Exception as e:
            logger.error(f"BLEU computation failed: {str(e)}")
            return -2
