"""Tamil letters: segmentation, classification and traditional sort order.

Tamil is an abugida, not an alphabet. One written letter is often two or
three Unicode code points: a consonant plus a vowel sign, or a consonant
plus a pulli (virama). Counting code points therefore gives the wrong
answer for simple questions like "how long is this word". Everything in
this module works on written letters instead.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass

# The 12 independent vowels (uyir), in traditional order.
VOWELS = "அஆஇஈஉஊஎஏஐஒஓஔ"

# Aytham, the letter that sits between the vowels and the consonants.
AYTHAM = "ஃ"

# The 18 core consonants (mei), in traditional order.
CONSONANTS = "கஙசஞடணதநபமயரலவழளறன"

# Grantha letters, borrowed for Sanskrit and loan words. They are common
# in everyday writing (ஜன்னல், ஸ்கூல், ஹோட்டல்) so the tool handles them,
# but it labels them separately so a count can say so honestly.
GRANTHA = "ஜஷஸஹ"

PULLI = "்"  # virama: kills the inherent vowel, க + pulli = க்

# Vowel signs (the dependent forms), in the same order as the vowels
# they stand for, starting from ஆ. The inherent "a" has no sign.
VOWEL_SIGNS = "ாிீுூெேைொோௌ"

# Two-part signs can also arrive decomposed (ெ + ா for ொ). Normalising
# to NFC first, which clean_text does, joins them back up. The letters
# module still copes if it is handed decomposed text directly, because
# segmentation glues every combining mark onto its base letter.

ALL_CONSONANTS = CONSONANTS + GRANTHA


def is_tamil_char(ch: str) -> bool:
    """True for any character in the Tamil Unicode block."""
    return "\u0b80" <= ch <= "\u0bff"


def _is_combining(ch: str) -> bool:
    return unicodedata.category(ch).startswith("M")


def split_letters(text: str) -> list[str]:
    """Split text into written letters (grapheme-like clusters).

    A base character keeps every combining mark that follows it, so
    கொ stays one letter. A pulli also joins the next consonant, so the
    conjunct in க்ஷ and ஸ்ரீ stays together as one written unit. Spaces
    and punctuation are returned as their own items so nothing is lost;
    callers that only want letters can filter with classify().
    """
    letters: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        start = i
        i += 1
        # Glue combining marks (vowel signs, pulli, accents) to the base.
        while i < n and _is_combining(text[i]):
            joined = text[i] == PULLI and i + 1 < n and text[i + 1] in ALL_CONSONANTS
            i += 1
            if joined:
                # Conjunct: pulli + next consonant belong to this letter,
                # and that consonant may carry its own vowel sign.
                i += 1
                while i < n and _is_combining(text[i]):
                    i += 1
                break
        # Zero width joiner sequences stay with the letter before them.
        while i < n and text[i] == "\u200d":
            i += 1
            if i < n:
                i += 1
            while i < n and _is_combining(text[i]):
                i += 1
        letters.append(text[start:i])
    return letters


@dataclass(frozen=True)
class LetterInfo:
    letter: str
    kind: str  # vowel, aytham, consonant, uyirmei, grantha, other
    base: str  # the consonant or vowel the letter is built on
    vowel: str  # independent vowel it sounds, "" if none or not Tamil


def classify(letter: str) -> LetterInfo:
    """Say what kind of letter one written unit is.

    - vowel: an independent vowel, அ ஆ இ ...
    - aytham: ஃ
    - consonant: a pure consonant with pulli, க் ங் ... (mei)
    - uyirmei: consonant plus vowel, க கா கி ... (the inherent அ counts)
    - grantha: the same two shapes built on ஜ ஷ ஸ ஹ or க்ஷ, labelled
      separately because they are not part of the core 18
    - other: Latin letters, digits, spaces, punctuation, anything else
    """
    if not letter:
        return LetterInfo(letter, "other", "", "")
    base = letter[0]
    if base in VOWELS:
        return LetterInfo(letter, "vowel", base, base)
    if base == AYTHAM:
        return LetterInfo(letter, "aytham", base, "")
    if base in ALL_CONSONANTS:
        rest = letter[1:]
        grantha = base in GRANTHA or letter.startswith("க்ஷ")
        if rest == PULLI:
            kind = "grantha" if grantha else "consonant"
            return LetterInfo(letter, kind, base, "")
        if rest == "":
            vowel = "அ"
        elif rest in VOWEL_SIGNS:
            vowel = VOWELS[VOWEL_SIGNS.index(rest) + 1]
        else:
            # Conjunct or an unusual mark: report the final vowel sign
            # if there is one, else treat it as a pure consonant cluster.
            sign = rest[-1] if rest and rest[-1] in VOWEL_SIGNS else ""
            vowel = VOWELS[VOWEL_SIGNS.index(sign) + 1] if sign else ""
            if rest.endswith(PULLI):
                vowel = ""
        kind = "grantha" if grantha else "uyirmei"
        return LetterInfo(letter, kind, base, vowel)
    return LetterInfo(letter, "other", base, "")


def letter_counts(text: str) -> dict[str, int]:
    """Count written letters by kind. Spaces and punctuation are left out."""
    counts = {"vowel": 0, "aytham": 0, "consonant": 0, "uyirmei": 0, "grantha": 0}
    for letter in split_letters(text):
        kind = classify(letter).kind
        if kind in counts:
            counts[kind] += 1
    counts["tamil_letters"] = sum(counts.values())
    return counts


def _letter_sort_key(letter: str) -> tuple[int, int, int]:
    """Traditional Tamil dictionary order for one written letter.

    Vowels first, then aytham, then consonants in traditional order.
    Inside one consonant, the pulli form comes first, then the inherent
    அ form, then ஆ, இ and so on: க், க, கா, கி, கீ, கு ...
    Non-Tamil letters sort after Tamil ones, by code point.
    """
    info = classify(letter)
    if info.kind == "vowel":
        return (0, VOWELS.index(info.base), 0)
    if info.kind == "aytham":
        return (1, 0, 0)
    if info.kind in ("consonant", "uyirmei", "grantha"):
        order = ALL_CONSONANTS.index(info.base)
        if info.vowel == "":
            sign_order = 0  # pulli form first
        else:
            sign_order = VOWELS.index(info.vowel) + 1
        return (2, order, sign_order)
    return (3, ord(letter[0]) if letter else 0, 0)


def tamil_sort_key(word: str) -> tuple:
    """Sort key that orders words the way a Tamil dictionary does.

    Python's default string sort follows code points, which puts
    vowel signs and pulli forms in the wrong places. This key walks
    the word letter by letter in traditional order instead. Shorter
    words that are a prefix of a longer word come first, as usual.
    """
    return tuple(_letter_sort_key(letter) for letter in split_letters(word.strip()))


def sort_tamil(words: list[str]) -> list[str]:
    """Return the words sorted in traditional Tamil order."""
    return sorted(words, key=tamil_sort_key)
