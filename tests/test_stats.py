import pytest

from conftest import DATA
from tamil_text_tools.stats import concordance, ngrams, text_stats, word_frequency


def test_word_frequency_orders_and_counts():
    rows = word_frequency("தமிழ் தமிழ் வணக்கம் தமிழ் வணக்கம் அன்பு")
    assert rows == [("தமிழ்", 3), ("வணக்கம்", 2), ("அன்பு", 1)]


def test_word_frequency_lower_cases_english_only():
    rows = word_frequency("The the THE தமிழ்")
    assert rows[0] == ("the", 3)


def test_word_frequency_stopwords():
    text = "அந்த வீடு மற்றும் இந்த வீடு"
    assert word_frequency(text, remove_stopwords=True) == [("வீடு", 2)]


def test_word_frequency_top_and_min_count():
    text = "அ ஆ அ இ அ ஆ"
    assert word_frequency(text, top=1) == [("அ", 3)]
    assert word_frequency(text, min_count=2) == [("அ", 3), ("ஆ", 2)]


def test_word_frequency_spelling_variants_stay_separate():
    rows = word_frequency("வீடு வீடு விடு")
    assert rows == [("வீடு", 2), ("விடு", 1)]


def test_ngrams_pairs_and_triples():
    text = "பாதுகாப்பு மிகவும் முக்கியம். பாதுகாப்பு மிகவும் முக்கியம்."
    assert ngrams(text, 2)[0] == ("பாதுகாப்பு மிகவும்", 2)
    assert ngrams(text, 3)[0] == ("பாதுகாப்பு மிகவும் முக்கியம்", 2)


def test_ngrams_rejects_n_below_two():
    with pytest.raises(ValueError):
        ngrams("தமிழ் வணக்கம்", 1)


def test_concordance_whole_word_only():
    text = "கட்டுமானம் முக்கியம். கட்டுமானத்தில் பாதுகாப்பு முக்கியம்."
    lines = concordance(text, "கட்டுமானம்")
    assert len(lines) == 1
    assert lines[0].sentence_number == 1
    assert lines[0].right == "முக்கியம்"


def test_concordance_context_width():
    text = "ஒன்று இரண்டு மூன்று நான்கு ஐந்து ஆறு ஏழு"
    (line,) = concordance(text, "நான்கு", width=2)
    assert line.left == "இரண்டு மூன்று"
    assert line.right == "ஐந்து ஆறு"


def test_concordance_no_match():
    assert concordance("தமிழ் வணக்கம்.", "கடல்") == []


def test_text_stats_small():
    stats = text_stats("தமிழ் வணக்கம். தமிழ் அழகு.")
    assert stats.words == 4
    assert stats.unique_words == 3
    assert stats.sentences == 2
    assert stats.avg_words_per_sentence == 2.0
    assert stats.tamil_word_share == 100.0
    assert stats.hapax_words == 2


def test_text_stats_mixed_script_share():
    stats = text_stats("தமிழ் வகுப்பு English class 10")
    assert stats.script_words == {"digit": 1, "latin": 2, "tamil": 2}
    assert stats.tamil_word_share == 40.0


def test_text_stats_empty():
    stats = text_stats("")
    assert stats.words == 0
    assert stats.sentences == 0
    assert stats.type_token_ratio == 0.0


def test_sample_safety_notice():
    text = (DATA / "safety_notice_ta.txt").read_text(encoding="utf-8")
    stats = text_stats(text)
    assert stats.words == 79
    assert stats.unique_words == 59
    assert stats.sentences == 13
    assert stats.paragraphs == 4
    assert stats.tamil_word_share == 100.0
    assert word_frequency(text, top=1) == [("வேண்டும்", 8)]
    assert ("பாதுகாப்பு மிகவும்", 2) in ngrams(text, 2)


def test_sample_community_class():
    text = (DATA / "community_class_ta.txt").read_text(encoding="utf-8")
    stats = text_stats(text)
    assert stats.words == 51
    assert stats.sentences == 10
    assert stats.script_words == {"digit": 2, "latin": 4, "tamil": 45}
    assert round(stats.tamil_word_share, 1) == 88.2
