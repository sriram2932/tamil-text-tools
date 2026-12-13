import pytest

from tamil_text_tools.letters import CONSONANTS, GRANTHA, VOWELS, VOWEL_SIGNS
from tamil_text_tools.transliterate import latin_to_tamil, tamil_to_latin


def test_iso_basic():
    assert tamil_to_latin("தமிழ் வணக்கம்") == "tamiḻ vaṇakkam"


def test_plain_basic():
    assert tamil_to_latin("தமிழ் வணக்கம்", "plain") == "thamizh vanakkam"


def test_iso_independent_vowels():
    assert tamil_to_latin(VOWELS) == "aāiīuūeēaioōau"


def test_iso_every_consonant_with_every_vowel_sign():
    # க கா கி கீ கு கூ கெ கே கை கொ கோ கௌ க்
    forms = "க" + "".join("க" + sign for sign in VOWEL_SIGNS) + "க்"
    assert tamil_to_latin(forms) == "kakākikīkukūkekēkaikokōkauk"


def test_iso_grantha_and_aytham():
    assert tamil_to_latin("ஜன்னல்") == "jaṉṉal"
    assert tamil_to_latin("ஹோட்டல்") == "hōṭṭal"
    assert tamil_to_latin("ஃ") == "ḵ"
    assert tamil_to_latin("க்ஷ") == "kṣa"
    assert tamil_to_latin("ஸ்ரீ") == "srī"


def test_plain_is_lossy_on_purpose():
    # ண, ந and ன all fold to na in plain spelling. That is exactly
    # why the plain scheme has no way back.
    assert tamil_to_latin("ணநன", "plain") == "nanana"
    assert tamil_to_latin("ணநன") == "ṇanaṉa"


def test_other_characters_pass_through():
    assert tamil_to_latin("SGD 10, தமிழ்!") == "SGD 10, tamiḻ!"


def test_unknown_scheme_rejected():
    with pytest.raises(ValueError):
        tamil_to_latin("தமிழ்", "tanglish")


def test_reverse_basic():
    assert latin_to_tamil("tamiḻ vaṇakkam") == "தமிழ் வணக்கம்"


def test_reverse_pulli_when_no_vowel_follows():
    assert latin_to_tamil("kaṭṭumāṉam") == "கட்டுமானம்"
    assert latin_to_tamil("pātukāppu") == "பாதுகாப்பு"


def test_reverse_independent_vowel_at_word_start():
    assert latin_to_tamil("aṉpu") == "அன்பு"
    assert latin_to_tamil("ilai") == "இலை"
    assert latin_to_tamil("ai") == "ஐ"


def test_reverse_accepts_ascii_long_vowels():
    assert latin_to_tamil("kaalam") == "காலம்"
    assert latin_to_tamil("neer") == "நீர்"
    assert latin_to_tamil("koayil") == "கோயில்"


def test_reverse_leaves_english_words_alone():
    # b, d, f, g, q, w, x, z are not in the scheme, and a capital
    # letter never starts a Tamil syllable here.
    assert latin_to_tamil("SGD 10") == "SGD 10"


def test_round_trip_words():
    words = [
        "தமிழ்", "வணக்கம்", "கட்டுமானம்", "பாதுகாப்பு", "மேற்பார்வையாளர்",
        "குழந்தை", "கேள்வி", "ஞாயிறு", "ஜன்னல்", "ஹோட்டல்", "ஸ்கூல்",
        "அஃது", "க்ஷ", "ஸ்ரீ", "ஔவை", "ஐந்து",
    ]
    for word in words:
        assert latin_to_tamil(tamil_to_latin(word)) == word, word


def test_round_trip_every_letter():
    # Every core and grantha consonant in every vowel form, plus pulli.
    for consonant in CONSONANTS + GRANTHA:
        forms = [consonant, consonant + "்"] + [
            consonant + sign for sign in VOWEL_SIGNS
        ]
        for form in forms:
            assert latin_to_tamil(tamil_to_latin(form)) == form, form
    for vowel in VOWELS:
        assert latin_to_tamil(tamil_to_latin(vowel)) == vowel
