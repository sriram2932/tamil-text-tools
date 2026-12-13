"""tamil-text-tools: small, honest utilities for Tamil text."""

from .letters import classify, letter_counts, sort_tamil, split_letters, tamil_sort_key
from .stats import concordance, ngrams, text_stats, word_frequency
from .text import clean_text, script_of, split_sentences, tokenise
from .transliterate import latin_to_tamil, tamil_to_latin

__version__ = "1.0.0"

__all__ = [
    "classify",
    "clean_text",
    "concordance",
    "latin_to_tamil",
    "letter_counts",
    "ngrams",
    "script_of",
    "sort_tamil",
    "split_letters",
    "split_sentences",
    "tamil_sort_key",
    "tamil_to_latin",
    "text_stats",
    "tokenise",
    "word_frequency",
]
