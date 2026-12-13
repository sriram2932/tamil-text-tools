"""Command line interface.

Every command takes a text file, or --text "..." for a short string,
or reads standard input when neither is given. Bad input exits with
code 2 and says what is wrong.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import report
from .letters import classify, sort_tamil, split_letters
from .stats import concordance, ngrams, text_stats, word_frequency
from .text import clean_text, split_sentences, tokenise
from .transliterate import latin_to_tamil, tamil_to_latin


def _add_input(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("file", nargs="?", help="UTF-8 text file to read")
    parser.add_argument("--text", help="text to use instead of a file")


def _read_input(args: argparse.Namespace) -> str:
    if args.text is not None:
        return args.text
    if args.file:
        path = Path(args.file)
        if not path.is_file():
            raise ValueError(f"file not found: {args.file}")
        return path.read_text(encoding="utf-8")
    if sys.stdin.isatty():
        raise ValueError("give a file, --text, or pipe text on standard input")
    return sys.stdin.read()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tamil-text-tools",
        description="Small utilities for Tamil text: letters, sentences, "
        "word counts, transliteration and Tamil sort order.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("stats", help="whole-text counts")
    _add_input(p)
    p.add_argument("--format", choices=("text", "markdown", "json"), default="text")

    p = sub.add_parser("freq", help="word frequency, most frequent first")
    _add_input(p)
    p.add_argument("--top", type=int, default=20, help="rows to show (default 20)")
    p.add_argument("--no-stopwords", action="store_true",
                   help="drop common Tamil and English function words")
    p.add_argument("--min-count", type=int, default=1)
    p.add_argument("--format", choices=("text", "markdown", "json"), default="text")

    p = sub.add_parser("ngrams", help="repeated word pairs or triples")
    _add_input(p)
    p.add_argument("--n", type=int, default=2)
    p.add_argument("--top", type=int, default=20)

    p = sub.add_parser("sentences", help="one sentence per line, numbered")
    _add_input(p)

    p = sub.add_parser("letters", help="split into written letters and label each")
    _add_input(p)

    p = sub.add_parser("transliterate", help="Tamil script to Latin letters")
    _add_input(p)
    p.add_argument("--scheme", choices=("iso", "plain"), default="iso")

    p = sub.add_parser("to-tamil", help="ISO Latin transliteration back to Tamil")
    _add_input(p)

    p = sub.add_parser("sort", help="sort lines in traditional Tamil order")
    _add_input(p)

    p = sub.add_parser("find", help="show every use of a word in context")
    p.add_argument("word", help="the whole word to look for")
    _add_input(p)
    p.add_argument("--width", type=int, default=5,
                   help="context words on each side (default 5)")

    p = sub.add_parser("clean", help="normalise encoding and spacing only")
    _add_input(p)
    p.add_argument("--keep-punctuation", action="store_true",
                   help="keep curly quotes and long dashes as they are")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        text = _read_input(args)
        output = _run(args, text)
    except (ValueError, UnicodeDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(output)
    return 0


def _run(args: argparse.Namespace, text: str) -> str:
    command = args.command
    if command == "stats":
        stats = text_stats(text)
        return {
            "text": report.stats_text,
            "markdown": report.stats_markdown,
            "json": report.stats_json,
        }[args.format](stats)
    if command == "freq":
        rows = word_frequency(
            text, top=args.top,
            remove_stopwords=args.no_stopwords, min_count=args.min_count,
        )
        total = len(tokenise(text))
        return {
            "text": report.frequency_text,
            "markdown": report.frequency_markdown,
            "json": report.frequency_json,
        }[args.format](rows, total)
    if command == "ngrams":
        rows = ngrams(text, args.n, top=args.top)
        if not rows:
            return "No repeated phrases found." if args.top else "No phrases found."
        return "\n".join(f"{phrase}  {count}" for phrase, count in rows)
    if command == "sentences":
        sentences = split_sentences(text)
        return "\n".join(f"{i}. {s}" for i, s in enumerate(sentences, 1)) \
            or "No sentences found."
    if command == "letters":
        rows = []
        for letter in split_letters(clean_text(text)):
            if letter.isspace():
                continue
            info = classify(letter)
            detail = info.kind
            if info.vowel and info.kind in ("uyirmei", "grantha"):
                detail += f", vowel {info.vowel}"
            rows.append(f"{letter}  {detail}")
        return "\n".join(rows) or "No letters found."
    if command == "transliterate":
        return tamil_to_latin(text, args.scheme)
    if command == "to-tamil":
        return latin_to_tamil(text.strip())
    if command == "sort":
        words = [line.strip() for line in text.splitlines() if line.strip()]
        return "\n".join(sort_tamil(words))
    if command == "find":
        return report.concordance_text(
            concordance(text, args.word, width=args.width), args.word
        )
    if command == "clean":
        return clean_text(text, fold_punctuation=not args.keep_punctuation)
    raise ValueError(f"unknown command {command!r}")  # pragma: no cover
