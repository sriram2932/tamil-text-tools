"""Transliteration between Tamil script and Latin letters.

Two schemes, because they serve two different readers:

- "iso" follows ISO 15919 closely, with diacritics (ā, ṭ, ḻ, ṉ). It is
  one-to-one, so latin_to_tamil can turn it back into the exact Tamil
  it came from. Use it when the spelling has to survive the trip.
- "plain" is plain ASCII the way people type Tanglish on a phone
  (thamizh, vaazhkkai). It reads easily but it is lossy: ண, ந and ன
  all become "na", so it cannot be turned back reliably. The tool
  refuses to pretend otherwise and latin_to_tamil does not accept it.

Honest limit: transliteration is spelling, not pronunciation. ச is
"ca" in ISO whether it sounds like sa or cha in the word, and a final
-u that is barely spoken (வீடு, vīṭu) is still written out.
"""

from __future__ import annotations

import unicodedata

from .letters import AYTHAM, CONSONANTS, GRANTHA, PULLI, VOWELS, VOWEL_SIGNS

# Independent vowels in each scheme, in traditional order.
_ISO_VOWELS = ["a", "ā", "i", "ī", "u", "ū", "e", "ē", "ai", "o", "ō", "au"]
_PLAIN_VOWELS = ["a", "aa", "i", "ee", "u", "oo", "e", "ae", "ai", "o", "oa", "au"]

# Consonant stems (the sound without its vowel), traditional order,
# then the grantha letters.
_ISO_STEMS = [
    "k", "ṅ", "c", "ñ", "ṭ", "ṇ", "t", "n", "p", "m",
    "y", "r", "l", "v", "ḻ", "ḷ", "ṟ", "ṉ",
    "j", "ṣ", "s", "h",
]
_PLAIN_STEMS = [
    "k", "ng", "s", "ny", "d", "n", "th", "n", "p", "m",
    "y", "r", "l", "v", "zh", "l", "r", "n",
    "j", "sh", "s", "h",
]

_ALL = CONSONANTS + GRANTHA
_SCHEMES = {
    "iso": (_ISO_VOWELS, _ISO_STEMS, "ḵ"),
    "plain": (_PLAIN_VOWELS, _PLAIN_STEMS, "kh"),
}


def tamil_to_latin(text: str, scheme: str = "iso") -> str:
    """Write Tamil text in Latin letters. Other characters pass through.

    >>> tamil_to_latin("தமிழ் வணக்கம்")
    'tamiḻ vaṇakkam'
    >>> tamil_to_latin("தமிழ் வணக்கம்", "plain")
    'thamizh vanakkam'
    """
    if scheme not in _SCHEMES:
        raise ValueError(f"unknown scheme {scheme!r}, use 'iso' or 'plain'")
    vowels, stems, aytham = _SCHEMES[scheme]
    text = unicodedata.normalize("NFC", text)
    out: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in VOWELS:
            out.append(vowels[VOWELS.index(ch)])
            i += 1
        elif ch == AYTHAM:
            out.append(aytham)
            i += 1
        elif ch in _ALL:
            stem = stems[_ALL.index(ch)]
            nxt = text[i + 1] if i + 1 < len(text) else ""
            if nxt == PULLI:
                out.append(stem)
                i += 2
            elif nxt and nxt in VOWEL_SIGNS:
                out.append(stem + vowels[VOWEL_SIGNS.index(nxt) + 1])
                i += 2
            else:
                out.append(stem + vowels[0])  # inherent a
                i += 1
        else:
            out.append(ch)
            i += 1
    return "".join(out)


# Reverse maps for the ISO scheme. Long vowels also accept the common
# ASCII spellings aa, ee, oo, ae and oa, because that is how people type them
# when they have no diacritics. Everything else must be exact ISO,
# otherwise the spelling is genuinely ambiguous and guessing would
# silently produce the wrong Tamil.
_REVERSE_VOWELS = {
    "a": "அ", "ā": "ஆ", "aa": "ஆ", "i": "இ", "ī": "ஈ", "ee": "ஈ",
    "u": "உ", "ū": "ஊ", "oo": "ஊ", "e": "எ", "ē": "ஏ", "ae": "ஏ",
    "ai": "ஐ", "o": "ஒ", "ō": "ஓ", "oa": "ஓ", "au": "ஔ",
}
_REVERSE_SIGNS = {
    "ā": "ா", "aa": "ா", "i": "ி", "ī": "ீ", "ee": "ீ",
    "u": "ு", "ū": "ூ", "oo": "ூ", "e": "ெ", "ē": "ே", "ae": "ே",
    "ai": "ை", "o": "ொ", "ō": "ோ", "oa": "ோ", "au": "ௌ",
}
_REVERSE_STEMS = {stem: ch for stem, ch in zip(_ISO_STEMS, _ALL)}
_REVERSE_STEMS["ḵ"] = AYTHAM

# Longest spellings first, so "ai" wins over "a" and "aa" over "a".
_VOWEL_SPELLINGS = sorted(_REVERSE_VOWELS, key=len, reverse=True)
_STEM_SPELLINGS = sorted(_REVERSE_STEMS, key=len, reverse=True)


def latin_to_tamil(text: str) -> str:
    """Turn ISO transliteration back into Tamil script.

    A consonant with no vowel after it takes a pulli, so "tamiḻ"
    becomes தமிழ் and "vaṇakkam" becomes வணக்கம். A vowel standing on
    its own becomes the independent vowel letter. Spaces, digits and
    punctuation pass through. Latin letters that are not part of the
    scheme (b, d, f, g, q, w, x, z) also pass through unchanged, so
    an English word mixed into the text is left alone rather than
    mangled into Tamil it never was.

    >>> latin_to_tamil("tamiḻ vaṇakkam")
    'தமிழ் வணக்கம்'
    """
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        stem = _match(text, i, _STEM_SPELLINGS)
        if stem is not None:
            base = _REVERSE_STEMS[stem]
            i += len(stem)
            if base == AYTHAM:
                out.append(base)
                continue
            vowel = _match(text, i, _VOWEL_SPELLINGS)
            if vowel is None:
                out.append(base + PULLI)
            elif vowel == "a":
                out.append(base)
                i += 1
            else:
                out.append(base + _REVERSE_SIGNS[vowel])
                i += len(vowel)
            continue
        vowel = _match(text, i, _VOWEL_SPELLINGS)
        if vowel is not None:
            out.append(_REVERSE_VOWELS[vowel])
            i += len(vowel)
            continue
        out.append(text[i])
        i += 1
    return unicodedata.normalize("NFC", "".join(out))


def _match(text: str, i: int, spellings: list[str]) -> str | None:
    for spelling in spellings:
        if text.startswith(spelling, i):
            return spelling
    return None
