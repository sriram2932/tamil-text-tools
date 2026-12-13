"""Cleaning, sentence splitting and word tokenising for Tamil text.

The text I meet in evaluation work is rarely clean Tamil on its own.
It is Tamil mixed with English words, numbers, prices and names, pasted
from phones and PDFs. So these helpers are written for mixed text:
they keep English words and numbers as tokens, they do not split a
sentence at the dot in 3.5 or in "Dr. Kumar", and cleaning never
changes what the words say, only how they are encoded and spaced.
"""

from __future__ import annotations

import re
import unicodedata

from .letters import is_tamil_char, split_letters

# Characters that carry no meaning in pasted text and break matching:
# zero width space, zero width non-joiner, byte order mark, soft hyphen.
_INVISIBLE = dict.fromkeys([0x200B, 0x200C, 0xFEFF, 0x00AD], None)

# Curly quotes and dashes pasted from documents, folded to plain ASCII
# so search and frequency counts treat them as the same character.
_FOLD = {
    0x2018: "'",
    0x2019: "'",
    0x201C: '"',
    0x201D: '"',
    0x2013: "-",
    0x2014: "-",
    0x00A0: " ",  # non-breaking space
}


def clean_text(text: str, *, fold_punctuation: bool = True) -> str:
    """Normalise text without changing its words.

    - NFC normalisation, so a two-part vowel sign typed as two code
      points (ெ + ா) becomes the single sign (ொ) every tool expects.
    - Invisible characters removed (zero width space and friends).
    - Curly quotes and long dashes folded to plain ASCII, optional.
    - Runs of spaces and tabs collapsed to one space, blank lines kept
      as a single blank line, trailing spaces trimmed.

    The zero width joiner is kept on purpose: Tamil conjuncts typed
    with it would change shape without it.
    """
    text = unicodedata.normalize("NFC", text)
    text = text.translate(_INVISIBLE)
    if fold_punctuation:
        text = text.translate(_FOLD)
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    out: list[str] = []
    for line in lines:
        if line == "" and (not out or out[-1] == ""):
            continue
        out.append(line)
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out)


# Abbreviations whose dot does not end a sentence. English ones matter
# because Singapore Tamil text is full of English names and titles.
_ABBREVIATIONS = {
    "dr", "mr", "mrs", "ms", "prof", "st", "no", "fig", "etc", "e.g",
    "i.e", "vs", "approx", "sgd", "rs",
}

_SENTENCE_END = ".?!।"
_CLOSERS = "\"')]}”’"


def split_sentences(text: str) -> list[str]:
    """Split mixed Tamil and English text into sentences.

    A sentence ends at . ? or ! (or the danda । some writers use),
    followed by a space, a closing quote or bracket, or the end of the
    text. Three cases are not sentence ends: a decimal number (3.5),
    an initial (S. Kumar), and a known abbreviation (Dr. Kumar).
    An ellipsis (...) counts as one ending, not three.

    Honest limit: this is rules, not understanding. A sentence that
    ends with an abbreviation will be joined to the next one.
    """
    text = clean_text(text)
    if not text:
        return []
    sentences: list[str] = []
    start = 0
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch not in _SENTENCE_END:
            i += 1
            continue
        # Ellipsis: treat the whole run of dots as one mark.
        end = i + 1
        if ch == ".":
            while end < n and text[end] == ".":
                end += 1
            if end - i == 1 and _dot_is_not_an_end(text, i):
                i = end
                continue
        # Closing quotes and brackets belong to the sentence.
        while end < n and text[end] in _CLOSERS:
            end += 1
        if end >= n or text[end] in " \n":
            sentence = text[start:end].strip()
            if sentence:
                sentences.append(sentence)
            start = end
            i = end
        else:
            i = end
    tail = text[start:].strip()
    if tail:
        sentences.append(tail)
    return sentences


def _dot_is_not_an_end(text: str, i: int) -> bool:
    before = text[i - 1] if i > 0 else ""
    after = text[i + 1] if i + 1 < len(text) else ""
    if before.isdigit() and after.isdigit():
        return True  # decimal number, 3.5
    # The word right before the dot, letters and inner dots included.
    j = i - 1
    while j >= 0 and (text[j].isalpha() or text[j] == "."):
        j -= 1
    word = text[j + 1 : i]
    if len(word) == 1 and word.isalpha():
        return True  # initial, S. Kumar
    if word.lower() in _ABBREVIATIONS:
        return True
    return False


# A word token: Tamil letters with their signs, Latin words (with an
# inner apostrophe or hyphen kept), or numbers with decimals and commas.
_TOKEN_RE = re.compile(
    r"[\u0b80-\u0bff]+"
    r"|[A-Za-z]+(?:['-][A-Za-z]+)*"
    r"|\d+(?:[.,]\d+)*"
)


def tokenise(text: str) -> list[str]:
    """Split text into word and number tokens, punctuation dropped.

    Tamil words stay whole because the pattern matches the full Tamil
    block, vowel signs and pulli included. English words keep an inner
    apostrophe or hyphen (don't, well-known). Numbers keep decimals
    and thousand commas (3.5, 1,250). Case is preserved; callers that
    count words lower-case first where that makes sense.
    """
    return _TOKEN_RE.findall(clean_text(text))


def script_of(token: str) -> str:
    """Which script a token is written in: tamil, latin, digit, mixed."""
    has_tamil = any(is_tamil_char(ch) for ch in token)
    has_latin = any(ch.isascii() and ch.isalpha() for ch in token)
    has_digit = any(ch.isdigit() for ch in token)
    kinds = [name for name, present in
             (("tamil", has_tamil), ("latin", has_latin), ("digit", has_digit))
             if present]
    if len(kinds) == 1:
        return kinds[0]
    return "mixed" if kinds else "other"


def word_letter_length(word: str) -> int:
    """Length of a word in written letters, not code points.

    தமிழ் is 3 letters (த, மி, ழ்) even though it is 5 code points.
    """
    return len(split_letters(word))
