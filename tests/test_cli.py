import json

from conftest import DATA
from tamil_text_tools.cli import main


def test_cli_stats_text(capsys):
    assert main(["stats", str(DATA / "safety_notice_ta.txt")]) == 0
    out = capsys.readouterr().out
    assert "Words: 79" in out
    assert "Tamil share of words: 100.0%" in out


def test_cli_stats_json(capsys):
    assert main(["stats", "--format", "json", "--text", "தமிழ் வணக்கம்."]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["words"] == 2
    assert data["tamil_letters"] == 7


def test_cli_stats_markdown(capsys):
    assert main(["stats", "--format", "markdown", "--text", "தமிழ்."]) == 0
    assert "| Words | 1 |" in capsys.readouterr().out


def test_cli_freq(capsys):
    assert main(["freq", "--top", "2", str(DATA / "safety_notice_ta.txt")]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert lines[0].startswith("வேண்டும்")
    assert "8" in lines[0]


def test_cli_sentences(capsys):
    assert main(["sentences", str(DATA / "community_class_ta.txt")]) == 0
    out = capsys.readouterr().out
    assert "4. Dr. Kumar" in out
    assert "9.30" in out


def test_cli_letters(capsys):
    assert main(["letters", "--text", "தமிழ்"]) == 0
    out = capsys.readouterr().out
    assert "த  uyirmei" in out
    assert "ழ்  consonant" in out


def test_cli_transliterate_and_back(capsys):
    assert main(["transliterate", "--text", "தமிழ் வணக்கம்"]) == 0
    assert capsys.readouterr().out.strip() == "tamiḻ vaṇakkam"
    assert main(["transliterate", "--scheme", "plain", "--text", "தமிழ்"]) == 0
    assert capsys.readouterr().out.strip() == "thamizh"
    assert main(["to-tamil", "--text", "tamiḻ vaṇakkam"]) == 0
    assert capsys.readouterr().out.strip() == "தமிழ் வணக்கம்"


def test_cli_sort(capsys):
    assert main(["sort", str(DATA / "words_unsorted.txt")]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert lines[0] == "அம்மா"
    assert lines[-1] == "ஹோட்டல்"
    assert len(lines) == 24


def test_cli_find(capsys):
    assert main(["find", "வேண்டும்", str(DATA / "safety_notice_ta.txt")]) == 0
    out = capsys.readouterr().out
    assert out.startswith("8 use(s) of வேண்டும்")


def test_cli_clean(capsys):
    assert main(["clean", "--text", "தமிழ்\u200b   வணக்கம்"]) == 0
    assert capsys.readouterr().out.strip() == "தமிழ் வணக்கம்"


def test_cli_missing_file_exits_2(capsys):
    assert main(["stats", "no-such-file.txt"]) == 2
    assert "file not found" in capsys.readouterr().err


def test_cli_ngrams(capsys):
    assert main(["ngrams", "--top", "3", str(DATA / "safety_notice_ta.txt")]) == 0
    out = capsys.readouterr().out
    assert "பாதுகாப்பு மிகவும்  2" in out
