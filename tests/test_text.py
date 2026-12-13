import unicodedata

from tamil_text_tools.text import (
    clean_text,
    script_of,
    split_sentences,
    tokenise,
    word_letter_length,
)


def test_clean_joins_decomposed_vowel_sign():
    decomposed = "க" + "ெ" + "ா"  # க + ெ + ா typed as two signs
    assert clean_text(decomposed) == "கொ"


def test_clean_removes_invisible_characters():
    assert clean_text("தமிழ்\u200b வணக்கம்\ufeff") == "தமிழ் வணக்கம்"


def test_clean_folds_curly_quotes_and_long_dashes():
    assert clean_text("“தமிழ்” \u2014 வணக்கம்") == '"தமிழ்" - வணக்கம்'


def test_clean_can_keep_punctuation():
    text = "“தமிழ்”"
    assert clean_text(text, fold_punctuation=False) == text


def test_clean_collapses_spaces_and_blank_lines():
    assert clean_text("அ   ஆ\n\n\n\nஇ  \n") == "அ ஆ\n\nஇ"


def test_sentences_basic_tamil():
    text = "தமிழ் அழகான மொழி. நான் தமிழ் பேசுவேன். நீங்கள் பேசுவீர்களா?"
    assert split_sentences(text) == [
        "தமிழ் அழகான மொழி.",
        "நான் தமிழ் பேசுவேன்.",
        "நீங்கள் பேசுவீர்களா?",
    ]


def test_sentences_decimal_is_not_an_end():
    assert split_sentences("வகுப்பு 9.30 மணிக்கு தொடங்கும். வாருங்கள்.") == [
        "வகுப்பு 9.30 மணிக்கு தொடங்கும்.",
        "வாருங்கள்.",
    ]


def test_sentences_initial_and_abbreviation_are_not_ends():
    assert split_sentences("Dr. S. Kumar வந்தார். அவர் பேசினார்.") == [
        "Dr. S. Kumar வந்தார்.",
        "அவர் பேசினார்.",
    ]


def test_sentences_ellipsis_is_one_end():
    assert split_sentences("அவர் யோசித்தார்... பிறகு பேசினார்.") == [
        "அவர் யோசித்தார்...",
        "பிறகு பேசினார்.",
    ]


def test_sentences_closing_quote_stays_with_sentence():
    assert split_sentences('அவர் "வணக்கம்." என்றார். பிறகு சென்றார்.') == [
        'அவர் "வணக்கம்."',
        "என்றார்.",
        "பிறகு சென்றார்.",
    ]


def test_sentences_no_final_full_stop():
    assert split_sentences("தமிழ் வணக்கம்") == ["தமிழ் வணக்கம்"]


def test_sentences_empty():
    assert split_sentences("  \n ") == []


def test_tokenise_mixed_text():
    text = "SGD 1,250 கட்டணம், வகுப்பு 9.30 மணிக்கு. Don't miss it."
    assert tokenise(text) == [
        "SGD", "1,250", "கட்டணம்", "வகுப்பு", "9.30", "மணிக்கு",
        "Don't", "miss", "it",
    ]


def test_tokenise_keeps_tamil_words_whole():
    assert tokenise("மேற்பார்வையாளரிடம் தெரிவிக்க வேண்டும்.") == [
        "மேற்பார்வையாளரிடம்", "தெரிவிக்க", "வேண்டும்",
    ]


def test_script_of():
    assert script_of("தமிழ்") == "tamil"
    assert script_of("English") == "latin"
    assert script_of("10") == "digit"
    assert script_of("தமிழ்10") == "mixed"


def test_word_letter_length_counts_letters_not_code_points():
    assert len("தமிழ்") == 5
    assert word_letter_length("தமிழ்") == 3
    assert word_letter_length("வணக்கம்") == 4


def test_clean_output_is_nfc():
    cleaned = clean_text("க" + unicodedata.normalize("NFD", "ொடி"))
    assert unicodedata.is_normalized("NFC", cleaned)
