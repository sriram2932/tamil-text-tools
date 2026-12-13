# tamil-text-tools

I do Tamil language evaluation work, and I kept hitting the same small
problems with Tamil text in Python. `len("தமிழ்")` says 5, but the word
has 3 written letters. Sorting a word list with Python's default sort
puts the words in code point order, not Tamil dictionary order. A
sentence splitter written for English breaks on "Dr. Kumar" and on the
time "9.30". And when I want to show a Tamil word to someone who cannot
read the script, I end up transliterating it by hand.

So I built the small toolkit I kept wishing for. It splits Tamil into
written letters, counts words and sentences in mixed Tamil and English
text, transliterates both ways, sorts in traditional Tamil order, and
shows every use of a word in context. Standard library only, no
downloads, nothing to configure.

## What it does

- **Written letters, not code points.** தமிழ் splits into த, மி, ழ்.
  Two-part vowel signs stay with their consonant, and conjuncts like
  க்ஷ and ஸ்ரீ stay together as one written unit.
- **Letter kinds.** Each letter is labelled a vowel (uyir), aytham,
  pure consonant (mei), consonant plus vowel (uyirmei), or grantha
  (ஜ ஷ ஸ ஹ and க்ஷ), so a count can say honestly how much of a text
  uses borrowed letters.
- **Sentence splitting for mixed text.** Tamil sentences end at . ? or
  !, but a decimal (9.30), an initial (S. Kumar) and a known
  abbreviation (Dr. Kumar) do not end a sentence. An ellipsis counts
  as one ending.
- **Word frequency and repeated phrases.** Most frequent words first,
  with shares, an optional stopword filter for common Tamil and
  English function words, and bigram or trigram counts for fixed
  phrases and copied boilerplate.
- **Whole-text statistics.** Words, unique words, words used once,
  sentences, average sentence length, average word length in letters,
  type-token ratio, and the Tamil share of the words, which is the
  quickest way I know to check whether a "Tamil" text really is one.
- **Transliteration, two schemes.** ISO 15919 style with diacritics
  (tamiḻ vaṇakkam) is one-to-one, so it converts back to the exact
  Tamil it came from. Plain ASCII Tanglish style (thamizh vanakkam)
  reads easily but is lossy, and the tool says so instead of
  pretending it can be reversed.
- **Traditional Tamil sort order.** Vowels first, then aytham, then
  consonants in traditional order, and inside one consonant the pulli
  form first, then க, கா, கி, கீ and so on.
- **Concordance.** Every whole-word use of a word, with context words
  on each side and the sentence number, so I can read it in place.
- **Cleaning that does not change words.** NFC normalisation (so a
  vowel sign typed as two code points becomes one), invisible
  characters removed, curly quotes and long dashes folded to plain
  ASCII, spacing tidied.

## The sample texts

Two short texts I wrote for this repo, in `data/`:

- `safety_notice_ta.txt`: a construction site safety notice, 4
  paragraphs of plain Tamil.
- `community_class_ta.txt`: a note about a Saturday Tamil class, with
  the English words, name, time and price mixed in the way real
  Singapore Tamil text has them.
- `words_unsorted.txt`: 24 words for the sort command.

Real results from running the tool on them:

- The safety notice is 79 words, 59 of them unique, in 13 sentences
  averaging 6.1 words. வேண்டும் (must) appears 8 times, 10.1% of all
  words, which tells you the register of a safety notice in one
  number. கூடாது (must not), பாதுகாப்பு (safety) and வேலை (work)
  appear 3 times each. The repeated phrases are ஒவ்வொரு நாளும்,
  பாதுகாப்பு மிகவும் and மிகவும் முக்கியம், twice each.
- Its 290 Tamil letters break down as 10 vowels, 42 pure consonants
  and 238 consonant plus vowel letters, with no aytham and no
  grantha letters. Average word length is 3.7 letters.
- The community class note is 51 words: 45 Tamil, 4 Latin and 2
  numbers, so 88.2% Tamil by word count. The sentence splitter keeps
  "Dr. Kumar" and "9.30" inside their sentences and finds 10
  sentences, not 12.
- Sorting the 24 sample words puts அம்மா and அன்பு first, the க words
  in vowel order (கடல், காலம், கிளி, குழந்தை, கேள்வி, கை, கொடி,
  கோயில்), and the grantha words ஜன்னல், ஸ்கூல் and ஹோட்டல் last,
  after the core consonants.

Generated examples are in `examples/`, and
`python scripts/make_examples.py` rebuilds them.

## How to run it

```bash
python -m tamil_text_tools stats data/safety_notice_ta.txt
python -m tamil_text_tools stats data/community_class_ta.txt --format json
python -m tamil_text_tools freq data/safety_notice_ta.txt --top 10
python -m tamil_text_tools freq data/safety_notice_ta.txt --no-stopwords
python -m tamil_text_tools ngrams data/safety_notice_ta.txt --top 5
python -m tamil_text_tools sentences data/community_class_ta.txt
python -m tamil_text_tools letters --text "தமிழ் க்ஷ ஸ்ரீ"
python -m tamil_text_tools transliterate --text "தமிழ் வணக்கம்"
python -m tamil_text_tools transliterate --scheme plain --text "தமிழ் வணக்கம்"
python -m tamil_text_tools to-tamil --text "tamiḻ vaṇakkam"
python -m tamil_text_tools sort data/words_unsorted.txt
python -m tamil_text_tools find வேண்டும் data/safety_notice_ta.txt
python -m tamil_text_tools clean --text "தமிழ்   வணக்கம்"
```

Every command takes a file, `--text "..."`, or piped standard input.
Bad input, like a missing file, exits with code 2 and says what is
wrong.

As a library:

```python
from tamil_text_tools import (
    split_letters, split_sentences, word_frequency,
    tamil_to_latin, latin_to_tamil, sort_tamil, text_stats,
)

split_letters("தமிழ்")            # ['த', 'மி', 'ழ்']
tamil_to_latin("வணக்கம்")         # 'vaṇakkam'
latin_to_tamil("vaṇakkam")         # 'வணக்கம்'
sort_tamil(["வீடு", "அன்பு"])      # ['அன்பு', 'வீடு']
```

## Transliteration, honestly

The ISO scheme maps every Tamil letter to one Latin spelling and back.
The test suite round-trips every core and grantha consonant in every
vowel form, plus the pulli form and all 12 vowels, and checks the
spelling comes back exact. Long vowels also accept the ASCII spellings
people type without diacritics (aa, ee, oo, ae, oa), so "kaalam"
gives காலம் while "kalam" gives கலம். The spelling has to say which
vowel it means. That is the point.

The plain scheme is for reading, not for round trips. ண, ந and ன all
become "na", ல and ள both become "la", so the original spelling is
gone. `latin_to_tamil` therefore only accepts the ISO scheme, and
Latin letters outside the scheme (b, d, f, g, q, w, x, z) pass through
unchanged, so an English word in the text is left alone rather than
mangled into Tamil it never was.

Transliteration is spelling, not pronunciation. ச is "ca" in ISO
whether it sounds like sa or cha in that word, and the final -u in
வீடு (vīṭu) is written out even though it is barely spoken.

## Limits I know about

- **No stemming or lemmatising.** வேலை and வேலையை count as two
  words, and the concordance matches whole words only, so searching
  கட்டுமானம் does not find கட்டுமானத்தில். Tamil case endings make
  this a real limit, and I would rather state it than hide it behind
  a stemmer that guesses wrong.
- **Sentence splitting is rules, not understanding.** A sentence that
  genuinely ends with an abbreviation will be joined to the next one.
- **The stopword list is short.** It covers common function words for
  reading a frequency table. It is not a grammar of Tamil.
- **Sort order follows the traditional letter order.** Dictionaries
  differ on small points, like where grantha words sit. Here they sit
  after the core consonants, in ஜ ஷ ஸ ஹ order.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

77 tests passing. They cover letter splitting (pulli, two-part vowel
signs, conjuncts), letter kinds, sort order, cleaning, sentence
splitting (decimals, initials, abbreviations, ellipsis), tokenising
mixed text, frequency and n-gram counts, concordance context, the
sample text statistics, the CLI commands, and the transliteration
round trip for every letter form. One bug the tests caught during the
build: a consonant at the end of a word was transliterated with a long
vowel (க became "kā") because an empty next-character check matched
every string in Python. It is fixed and covered.

## Layout

- `tamil_text_tools/letters.py`: letter splitting, kinds, sort order
- `tamil_text_tools/text.py`: cleaning, sentences, tokens
- `tamil_text_tools/transliterate.py`: both schemes, both directions
- `tamil_text_tools/stats.py`: frequency, n-grams, concordance, stats
- `tamil_text_tools/report.py`: text, Markdown and JSON output
- `tamil_text_tools/cli.py`: the command line interface
- `data/`: the sample texts I wrote for this repo
- `examples/`: generated reports from the sample texts
- `tests/`: the pytest suite

## Why I built it

Tamil is my first language, and it is also the skill behind a lot of
the AI training and evaluation work I apply for. The tools for English
text are everywhere. The small, correct helpers for Tamil, the ones
that know a pulli from a vowel sign, are not. This is my start on
that, and it pairs with my tamil-text-classifier repo: that one
classifies Tamil sentences by topic, this one is the text handling
underneath work like it.
