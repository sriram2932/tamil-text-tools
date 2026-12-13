from tamil_text_tools.letters import (
    classify,
    letter_counts,
    sort_tamil,
    split_letters,
)


def test_simple_word_splits_into_written_letters():
    assert split_letters("தமிழ்") == ["த", "மி", "ழ்"]


def test_two_part_vowel_sign_stays_with_its_consonant():
    assert split_letters("கொடி") == ["கொ", "டி"]
    assert split_letters("கோயில்") == ["கோ", "யி", "ல்"]


def test_conjunct_stays_together():
    assert split_letters("க்ஷ") == ["க்ஷ"]
    assert split_letters("ஸ்ரீ") == ["ஸ்ரீ"]


def test_spaces_and_punctuation_are_kept_as_items():
    assert split_letters("அ ஆ.") == ["அ", " ", "ஆ", "."]


def test_empty_text():
    assert split_letters("") == []


def test_classify_vowel_and_aytham():
    assert classify("அ").kind == "vowel"
    assert classify("ஔ").kind == "vowel"
    assert classify("ஃ").kind == "aytham"


def test_classify_pure_consonant():
    info = classify("க்")
    assert info.kind == "consonant"
    assert info.base == "க"
    assert info.vowel == ""


def test_classify_uyirmei_inherent_and_signed():
    assert classify("க").vowel == "அ"
    assert classify("கா").vowel == "ஆ"
    assert classify("கி").vowel == "இ"
    assert classify("கொ").vowel == "ஒ"
    assert classify("கௌ").vowel == "ஔ"
    assert classify("கா").kind == "uyirmei"


def test_classify_grantha_separately():
    assert classify("ஜ").kind == "grantha"
    assert classify("ஸ்").kind == "grantha"
    assert classify("க்ஷ").kind == "grantha"
    assert classify("ஹோ").vowel == "ஓ"


def test_classify_other_scripts():
    assert classify("a").kind == "other"
    assert classify("5").kind == "other"
    assert classify(" ").kind == "other"


def test_letter_counts():
    counts = letter_counts("தமிழ் வணக்கம்")
    assert counts["uyirmei"] == 5  # த மி வ ண க
    assert counts["consonant"] == 2  # ழ் ம்
    assert counts["tamil_letters"] == 7


def test_letter_counts_ignores_latin_and_digits():
    counts = letter_counts("SGD 10 தமிழ்")
    assert counts["tamil_letters"] == 3


def test_sort_vowels_before_consonants():
    assert sort_tamil(["கடல்", "அன்பு", "இலை"]) == ["அன்பு", "இலை", "கடல்"]


def test_sort_inside_one_consonant_by_vowel():
    words = ["கோயில்", "கடல்", "கை", "கிளி", "காலம்", "கொடி", "கேள்வி", "குழந்தை"]
    assert sort_tamil(words) == [
        "கடல்", "காலம்", "கிளி", "குழந்தை", "கேள்வி", "கை", "கொடி", "கோயில்",
    ]


def test_sort_pulli_before_inherent_vowel():
    assert sort_tamil(["கல்", "க்"]) == ["க்", "கல்"]


def test_sort_consonant_traditional_order():
    words = ["மரம்", "சந்தை", "ஞாயிறு", "தமிழ்", "நண்பன்", "பள்ளி"]
    assert sort_tamil(words) == ["சந்தை", "ஞாயிறு", "தமிழ்", "நண்பன்", "பள்ளி", "மரம்"]


def test_sort_grantha_after_core_consonants():
    assert sort_tamil(["ஜன்னல்", "வீடு", "ஹோட்டல்"]) == ["வீடு", "ஜன்னல்", "ஹோட்டல்"]


def test_sort_prefix_word_first():
    assert sort_tamil(["கடல்", "கட"]) == ["கட", "கடல்"]
