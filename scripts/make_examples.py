"""Regenerate the files in examples/ from the sample data.

Run from the repo root: python scripts/make_examples.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tamil_text_tools import report
from tamil_text_tools.letters import sort_tamil
from tamil_text_tools.stats import text_stats, word_frequency
from tamil_text_tools.text import tokenise
from tamil_text_tools.transliterate import tamil_to_latin

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    safety = (ROOT / "data" / "safety_notice_ta.txt").read_text(encoding="utf-8")
    community = (ROOT / "data" / "community_class_ta.txt").read_text(encoding="utf-8")
    words = [
        line.strip()
        for line in (ROOT / "data" / "words_unsorted.txt").read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]
    examples = ROOT / "examples"
    examples.mkdir(exist_ok=True)
    (examples / "safety_notice_stats.md").write_text(
        report.stats_markdown(text_stats(safety)) + "\n", encoding="utf-8"
    )
    (examples / "safety_notice_freq.md").write_text(
        report.frequency_markdown(
            word_frequency(safety, top=15), len(tokenise(safety))
        )
        + "\n",
        encoding="utf-8",
    )
    (examples / "community_class_stats.json").write_text(
        report.stats_json(text_stats(community)) + "\n", encoding="utf-8"
    )
    (examples / "words_sorted.txt").write_text(
        "\n".join(sort_tamil(words)) + "\n", encoding="utf-8"
    )
    (examples / "safety_notice_transliterated.txt").write_text(
        tamil_to_latin(safety), encoding="utf-8"
    )
    print("examples written to", examples)


if __name__ == "__main__":
    main()
