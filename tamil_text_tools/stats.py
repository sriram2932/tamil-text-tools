"""Word frequency, n-grams, concordance and whole-text statistics.

These are the counts I reach for when checking Tamil text for
evaluation work: how much of it is actually Tamil, which words carry
the text, whether the same word is spelled two ways, and where a word
is used so I can read it in context.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from .letters import letter_counts, split_letters
from .text import clean_text, script_of, split_sentences, tokenise, word_letter_length

# Common Tamil function words. Removing them shows the words the text
# is about. The list is short on purpose: it is a reading aid, not a
# claim about Tamil grammar, and frequency counts say when it was used.
STOPWORDS = {
    "அந்த", "இந்த", "அது", "இது", "அவர்", "இவர்", "அவர்கள்",
    "நான்", "நீ", "நீங்கள்", "நாங்கள்", "நாம்", "அவன்", "அவள்",
    "ஒரு", "மற்றும்", "என்று", "என", "ஆக", "உள்ள", "இல்லை",
    "இருக்கும்", "இருந்து", "வரை", "பற்றி", "மூலம்", "போது",
    "என்ன", "எப்படி", "எங்கே", "எப்போது", "யார்", "ஏன்",
    "மிகவும்", "மிக", "அதிக", "குறைவு", "எல்லாம்", "சில", "பல",
    "the", "a", "an", "and", "or", "of", "to", "in", "is", "are",
    "was", "were", "for", "on", "with", "as", "at", "by", "it",
    "this", "that", "be", "from", "not", "have", "has",
}


def word_frequency(
    text: str,
    *,
    top: int | None = None,
    remove_stopwords: bool = False,
    min_count: int = 1,
) -> list[tuple[str, int]]:
    """Count words, most frequent first.

    English words are lower-cased so "The" and "the" count together.
    Tamil has no case, so Tamil words are counted as written, which
    means spelling variants stay visible as separate rows. Ties are
    broken alphabetically so the output is stable between runs.
    """
    counts: Counter[str] = Counter()
    for token in tokenise(text):
        word = token.lower() if script_of(token) == "latin" else token
        if remove_stopwords and word in STOPWORDS:
            continue
        counts[word] += 1
    rows = [(word, count) for word, count in counts.items() if count >= min_count]
    rows.sort(key=lambda row: (-row[1], row[0]))
    return rows[:top] if top is not None else rows


def ngrams(text: str, n: int = 2, *, top: int | None = None) -> list[tuple[str, int]]:
    """Count word pairs or triples, most frequent first.

    Repeated pairs are often fixed phrases (பாதுகாப்பு முக்கியம்) or
    copied boilerplate, both worth seeing when checking a text.
    """
    if n < 2:
        raise ValueError("n must be 2 or more")
    tokens = [t.lower() if script_of(t) == "latin" else t for t in tokenise(text)]
    counts: Counter[str] = Counter(
        " ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)
    )
    rows = sorted(counts.items(), key=lambda row: (-row[1], row[0]))
    return rows[:top] if top is not None else rows


@dataclass(frozen=True)
class ConcordanceLine:
    sentence_number: int  # 1-based, so it matches the sentences command
    left: str
    match: str
    right: str


def concordance(text: str, word: str, *, width: int = 5) -> list[ConcordanceLine]:
    """Every use of a word, with a few words of context on each side.

    Matching is on whole tokens, so searching கட்டுமானம் does not also
    match கட்டுமானத்தில். Tamil words carry case endings, so that is
    a real limit: search each form you care about. English matching
    ignores case.
    """
    lines: list[ConcordanceLine] = []
    target = word.lower() if script_of(word) == "latin" else word
    for number, sentence in enumerate(split_sentences(text), start=1):
        tokens = tokenise(sentence)
        for i, token in enumerate(tokens):
            probe = token.lower() if script_of(token) == "latin" else token
            if probe == target:
                lines.append(
                    ConcordanceLine(
                        sentence_number=number,
                        left=" ".join(tokens[max(0, i - width) : i]),
                        match=token,
                        right=" ".join(tokens[i + 1 : i + 1 + width]),
                    )
                )
    return lines


@dataclass
class TextStats:
    characters: int = 0
    letters: int = 0  # written letters, Tamil and other, spaces excluded
    tamil_letters: int = 0
    letter_kinds: dict[str, int] = field(default_factory=dict)
    words: int = 0
    unique_words: int = 0
    sentences: int = 0
    paragraphs: int = 0
    avg_words_per_sentence: float = 0.0
    avg_letters_per_word: float = 0.0
    type_token_ratio: float = 0.0
    hapax_words: int = 0  # words used exactly once
    longest_words: list[str] = field(default_factory=list)
    script_words: dict[str, int] = field(default_factory=dict)
    tamil_word_share: float = 0.0  # percent of words written in Tamil

    def to_dict(self) -> dict:
        return {
            "characters": self.characters,
            "letters": self.letters,
            "tamil_letters": self.tamil_letters,
            "letter_kinds": self.letter_kinds,
            "words": self.words,
            "unique_words": self.unique_words,
            "sentences": self.sentences,
            "paragraphs": self.paragraphs,
            "avg_words_per_sentence": round(self.avg_words_per_sentence, 2),
            "avg_letters_per_word": round(self.avg_letters_per_word, 2),
            "type_token_ratio": round(self.type_token_ratio, 4),
            "hapax_words": self.hapax_words,
            "longest_words": self.longest_words,
            "script_words": self.script_words,
            "tamil_word_share_pct": round(self.tamil_word_share, 1),
        }


def text_stats(text: str) -> TextStats:
    """Whole-text counts. Lengths are in written letters, not code points."""
    cleaned = clean_text(text)
    tokens = tokenise(cleaned)
    sentences = split_sentences(cleaned)
    kinds = letter_counts(cleaned)
    lowered = [t.lower() if script_of(t) == "latin" else t for t in tokens]
    counts = Counter(lowered)
    script_words: Counter[str] = Counter(script_of(t) for t in tokens)
    written = [letter for letter in split_letters(cleaned) if not letter.isspace()]
    longest = sorted(set(tokens), key=lambda w: (-word_letter_length(w), w))[:5]
    stats = TextStats(
        characters=len(cleaned),
        letters=len(written),
        tamil_letters=kinds["tamil_letters"],
        letter_kinds={k: v for k, v in kinds.items() if k != "tamil_letters"},
        words=len(tokens),
        unique_words=len(counts),
        sentences=len(sentences),
        paragraphs=len([p for p in cleaned.split("\n\n") if p.strip()]) if cleaned else 0,
        hapax_words=sum(1 for c in counts.values() if c == 1),
        longest_words=longest,
        script_words=dict(sorted(script_words.items())),
    )
    if stats.sentences:
        stats.avg_words_per_sentence = stats.words / stats.sentences
    if stats.words:
        stats.avg_letters_per_word = (
            sum(word_letter_length(t) for t in tokens) / stats.words
        )
        stats.type_token_ratio = stats.unique_words / stats.words
        stats.tamil_word_share = 100.0 * script_words.get("tamil", 0) / stats.words
    return stats
