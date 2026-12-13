"""Plain text, Markdown and JSON renderings of the counts."""

from __future__ import annotations

import json

from .stats import ConcordanceLine, TextStats
from .text import word_letter_length


def stats_text(stats: TextStats) -> str:
    kinds = stats.letter_kinds
    lines = [
        f"Characters: {stats.characters}",
        f"Written letters: {stats.letters} (Tamil {stats.tamil_letters})",
        "Tamil letter kinds: "
        f"vowels {kinds.get('vowel', 0)}, aytham {kinds.get('aytham', 0)}, "
        f"pure consonants {kinds.get('consonant', 0)}, "
        f"consonant plus vowel {kinds.get('uyirmei', 0)}, "
        f"grantha {kinds.get('grantha', 0)}",
        f"Words: {stats.words} ({stats.unique_words} unique, "
        f"{stats.hapax_words} used once)",
        f"Sentences: {stats.sentences} "
        f"(average {stats.avg_words_per_sentence:.1f} words)",
        f"Paragraphs: {stats.paragraphs}",
        f"Average word length: {stats.avg_letters_per_word:.1f} letters",
        f"Type-token ratio: {stats.type_token_ratio:.3f}",
        "Words by script: "
        + ", ".join(f"{name} {count}" for name, count in stats.script_words.items()),
        f"Tamil share of words: {stats.tamil_word_share:.1f}%",
    ]
    if stats.longest_words:
        lines.append("Longest words: " + ", ".join(stats.longest_words))
    return "\n".join(lines)


def stats_markdown(stats: TextStats) -> str:
    kinds = stats.letter_kinds
    rows = [
        ("Characters", stats.characters),
        ("Written letters", stats.letters),
        ("Tamil letters", stats.tamil_letters),
        ("Vowels (uyir)", kinds.get("vowel", 0)),
        ("Aytham", kinds.get("aytham", 0)),
        ("Pure consonants (mei)", kinds.get("consonant", 0)),
        ("Consonant plus vowel (uyirmei)", kinds.get("uyirmei", 0)),
        ("Grantha letters", kinds.get("grantha", 0)),
        ("Words", stats.words),
        ("Unique words", stats.unique_words),
        ("Words used once", stats.hapax_words),
        ("Sentences", stats.sentences),
        ("Average words per sentence", f"{stats.avg_words_per_sentence:.1f}"),
        ("Paragraphs", stats.paragraphs),
        ("Average word length (letters)", f"{stats.avg_letters_per_word:.1f}"),
        ("Type-token ratio", f"{stats.type_token_ratio:.3f}"),
        ("Tamil share of words", f"{stats.tamil_word_share:.1f}%"),
    ]
    lines = ["| Measure | Count |", "|---|---|"]
    lines += [f"| {name} | {value} |" for name, value in rows]
    if stats.longest_words:
        lines += ["", "Longest words: " + ", ".join(stats.longest_words)]
    return "\n".join(lines)


def stats_json(stats: TextStats) -> str:
    return json.dumps(stats.to_dict(), ensure_ascii=False, indent=2)


def frequency_text(rows: list[tuple[str, int]], total_words: int) -> str:
    if not rows:
        return "No words found."
    # Pad by written letters, not code points, or Tamil rows with
    # vowel signs and pulli drift out of line with the rest.
    width = max(word_letter_length(word) for word, _ in rows)
    lines = []
    for word, count in rows:
        share = 100.0 * count / total_words if total_words else 0.0
        pad = " " * (width - word_letter_length(word))
        lines.append(f"{word}{pad}  {count:>4}  {share:5.1f}%")
    return "\n".join(lines)


def frequency_markdown(rows: list[tuple[str, int]], total_words: int) -> str:
    lines = ["| Word | Count | Share |", "|---|---:|---:|"]
    for word, count in rows:
        share = 100.0 * count / total_words if total_words else 0.0
        lines.append(f"| {word} | {count} | {share:.1f}% |")
    return "\n".join(lines)


def frequency_json(rows: list[tuple[str, int]], total_words: int) -> str:
    data = [
        {
            "word": word,
            "count": count,
            "share_pct": round(100.0 * count / total_words, 1) if total_words else 0.0,
        }
        for word, count in rows
    ]
    return json.dumps(data, ensure_ascii=False, indent=2)


def concordance_text(lines: list[ConcordanceLine], word: str) -> str:
    if not lines:
        return f"No whole-word match for {word}."
    out = [f"{len(lines)} use(s) of {word}:"]
    for line in lines:
        context = " ".join(part for part in (line.left, f"[{line.match}]", line.right) if part)
        out.append(f"  sentence {line.sentence_number}: {context}")
    return "\n".join(out)
