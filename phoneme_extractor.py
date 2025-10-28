"""
Phoneme extraction and categorization for accent learning
"""
import eng_to_ipa as ipa
from collections import defaultdict


# Common IPA phoneme categories with descriptions
PHONEME_CATEGORIES = {
    # Vowels
    'i': {'name': 'i (bee)', 'type': 'vowel', 'example': 'bee, see, key'},
    'ɪ': {'name': 'ɪ (bit)', 'type': 'vowel', 'example': 'bit, sit, kit'},
    'ɛ': {'name': 'ɛ (bed)', 'type': 'vowel', 'example': 'bed, red, said'},
    'æ': {'name': 'æ (cat)', 'type': 'vowel', 'example': 'cat, bat, hat'},
    'ɑ': {'name': 'ɑ (father)', 'type': 'vowel', 'example': 'father, car, palm'},
    'ɔ': {'name': 'ɔ (caught)', 'type': 'vowel', 'example': 'caught, thought, law'},
    'ʊ': {'name': 'ʊ (book)', 'type': 'vowel', 'example': 'book, look, could'},
    'u': {'name': 'u (boot)', 'type': 'vowel', 'example': 'boot, food, blue'},
    'ʌ': {'name': 'ʌ (but)', 'type': 'vowel', 'example': 'but, cut, love'},
    'ə': {'name': 'ə (about)', 'type': 'vowel', 'example': 'about, comma, sofa'},
    'ɜ': {'name': 'ɜ (bird)', 'type': 'vowel', 'example': 'bird, heard, word'},
    'eɪ': {'name': 'eɪ (day)', 'type': 'diphthong', 'example': 'day, say, make'},
    'aɪ': {'name': 'aɪ (my)', 'type': 'diphthong', 'example': 'my, fly, time'},
    'ɔɪ': {'name': 'ɔɪ (boy)', 'type': 'diphthong', 'example': 'boy, toy, voice'},
    'aʊ': {'name': 'aʊ (now)', 'type': 'diphthong', 'example': 'now, how, out'},
    'oʊ': {'name': 'oʊ (go)', 'type': 'diphthong', 'example': 'go, home, know'},

    # Consonants - Stops
    'p': {'name': 'p (pen)', 'type': 'consonant', 'example': 'pen, cup, happy'},
    'b': {'name': 'b (book)', 'type': 'consonant', 'example': 'book, cab, rabbit'},
    't': {'name': 't (top)', 'type': 'consonant', 'example': 'top, cat, butter'},
    'd': {'name': 'd (dog)', 'type': 'consonant', 'example': 'dog, had, ladder'},
    'k': {'name': 'k (cat)', 'type': 'consonant', 'example': 'cat, back, school'},
    'g': {'name': 'g (go)', 'type': 'consonant', 'example': 'go, bag, bigger'},

    # Fricatives
    'f': {'name': 'f (fish)', 'type': 'consonant', 'example': 'fish, off, phone'},
    'v': {'name': 'v (van)', 'type': 'consonant', 'example': 'van, have, vivid'},
    'θ': {'name': 'θ (think)', 'type': 'consonant', 'example': 'think, bath, teeth'},
    'ð': {'name': 'ð (this)', 'type': 'consonant', 'example': 'this, father, breathe'},
    's': {'name': 's (see)', 'type': 'consonant', 'example': 'see, miss, city'},
    'z': {'name': 'z (zoo)', 'type': 'consonant', 'example': 'zoo, buzz, loses'},
    'ʃ': {'name': 'ʃ (ship)', 'type': 'consonant', 'example': 'ship, cash, nation'},
    'ʒ': {'name': 'ʒ (measure)', 'type': 'consonant', 'example': 'measure, vision, beige'},
    'h': {'name': 'h (house)', 'type': 'consonant', 'example': 'house, behind, who'},

    # Affricates
    'tʃ': {'name': 'tʃ (church)', 'type': 'consonant', 'example': 'church, catch, nature'},
    'dʒ': {'name': 'dʒ (judge)', 'type': 'consonant', 'example': 'judge, age, giant'},

    # Nasals
    'm': {'name': 'm (man)', 'type': 'consonant', 'example': 'man, ham, summer'},
    'n': {'name': 'n (no)', 'type': 'consonant', 'example': 'no, can, funny'},
    'ŋ': {'name': 'ŋ (sing)', 'type': 'consonant', 'example': 'sing, bank, finger'},

    # Liquids
    'l': {'name': 'l (let)', 'type': 'consonant', 'example': 'let, well, follow'},
    'r': {'name': 'r (red)', 'type': 'consonant', 'example': 'red, car, berry'},

    # Glides
    'w': {'name': 'w (we)', 'type': 'consonant', 'example': 'we, swim, quick'},
    'j': {'name': 'j (yes)', 'type': 'consonant', 'example': 'yes, you, few'},
}


def word_to_phonemes(word):
    """
    Convert a word to IPA phonemes

    Args:
        word: English word string

    Returns:
        String of IPA phonemes or None if conversion fails
    """
    try:
        phonemes = ipa.convert(word)
        return phonemes if phonemes != '*' else None
    except:
        return None


def extract_phonemes_from_word(word):
    """
    Extract individual phonemes from a word

    Args:
        word: English word string

    Returns:
        List of individual phoneme strings
    """
    phonemes_str = word_to_phonemes(word)
    if not phonemes_str:
        return []

    phonemes = []
    i = 0

    # Parse multi-character phonemes
    while i < len(phonemes_str):
        # Check for two-character phonemes
        if i < len(phonemes_str) - 1:
            two_char = phonemes_str[i:i+2]
            if two_char in PHONEME_CATEGORIES:
                phonemes.append(two_char)
                i += 2
                continue

        # Single character phoneme
        one_char = phonemes_str[i]
        if one_char in PHONEME_CATEGORIES:
            phonemes.append(one_char)

        i += 1

    return phonemes


def categorize_words_by_phoneme(word_data):
    """
    Organize words by the phonemes they contain

    Args:
        word_data: List of dicts with word, start, end, clip_path

    Returns:
        Dict mapping phoneme -> list of word entries containing that phoneme
    """
    phoneme_map = defaultdict(list)

    for word_entry in word_data:
        word = word_entry['word']
        phonemes = extract_phonemes_from_word(word)

        # Store the word under each phoneme it contains
        for phoneme in phonemes:
            if phoneme in PHONEME_CATEGORIES:
                # Store full word entry with the phoneme that triggered it
                entry = word_entry.copy()
                entry['phoneme'] = phoneme
                entry['ipa'] = word_to_phonemes(word)
                phoneme_map[phoneme].append(entry)

    return dict(phoneme_map)


def get_phoneme_coverage(word_data):
    """
    Calculate which phonemes are covered by the word list

    Args:
        word_data: List of dicts with word info

    Returns:
        Dict with coverage statistics
    """
    phoneme_map = categorize_words_by_phoneme(word_data)

    covered_phonemes = set(phoneme_map.keys())
    total_phonemes = len(PHONEME_CATEGORIES)

    # Group by type
    by_type = defaultdict(set)
    for phoneme in covered_phonemes:
        ptype = PHONEME_CATEGORIES[phoneme]['type']
        by_type[ptype].add(phoneme)

    return {
        'covered': len(covered_phonemes),
        'total': total_phonemes,
        'coverage_percent': (len(covered_phonemes) / total_phonemes) * 100,
        'by_type': {k: len(v) for k, v in by_type.items()},
        'covered_phonemes': sorted(covered_phonemes),
        'missing_phonemes': sorted(set(PHONEME_CATEGORIES.keys()) - covered_phonemes)
    }
