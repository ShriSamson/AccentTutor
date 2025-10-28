"""
Transcript processing and word extraction
"""
import re
from collections import Counter
import whisper


# Top 1000 most common English words (subset for filtering)
COMMON_WORDS = set([
    'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i',
    'it', 'for', 'not', 'on', 'with', 'he', 'as', 'you', 'do', 'at',
    'this', 'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her', 'she',
    'or', 'an', 'will', 'my', 'one', 'all', 'would', 'there', 'their', 'what',
    'so', 'up', 'out', 'if', 'about', 'who', 'get', 'which', 'go', 'me',
    'when', 'make', 'can', 'like', 'time', 'no', 'just', 'him', 'know', 'take',
    'people', 'into', 'year', 'your', 'good', 'some', 'could', 'them', 'see', 'other',
    'than', 'then', 'now', 'look', 'only', 'come', 'its', 'over', 'think', 'also',
    'back', 'after', 'use', 'two', 'how', 'our', 'work', 'first', 'well', 'way',
    'even', 'new', 'want', 'because', 'any', 'these', 'give', 'day', 'most', 'us',
    'is', 'was', 'are', 'been', 'has', 'had', 'were', 'said', 'did', 'having',
    'may', 'should', 'could', 'being', 'might', 'must', 'shall', 'can', 'will', 'would',
    'make', 'made', 'get', 'got', 'go', 'went', 'gone', 'come', 'came', 'take',
    'very', 'through', 'still', 'where', 'much', 'before', 'right', 'too', 'means',
    'old', 'any', 'same', 'tell', 'does', 'set', 'three', 'must', 'air', 'well',
    'also', 'play', 'small', 'end', 'put', 'home', 'read', 'hand', 'port', 'large',
    'spell', 'add', 'even', 'land', 'here', 'must', 'big', 'high', 'such', 'follow',
    'act', 'why', 'ask', 'men', 'change', 'went', 'light', 'kind', 'off', 'need',
    'house', 'picture', 'try', 'again', 'animal', 'point', 'mother', 'world', 'near',
    'build', 'self', 'earth', 'father', 'head', 'stand', 'own', 'page', 'should', 'country',
    'found', 'answer', 'school', 'grow', 'study', 'learn', 'plant', 'cover', 'food',
    'sun', 'four', 'between', 'state', 'keep', 'eye', 'never', 'last', 'let', 'thought',
    'city', 'tree', 'cross', 'farm', 'hard', 'start', 'might', 'story', 'saw', 'far',
    'sea', 'draw', 'left', 'late', 'run', "don't", 'while', 'press', 'close', 'night',
    'real', 'life', 'few', 'north', 'book', 'carry', 'took', 'science', 'eat', 'room',
    'friend', 'began', 'idea', 'fish', 'mountain', 'stop', 'once', 'base', 'hear',
    'horse', 'cut', 'sure', 'watch', 'color', 'face', 'wood', 'main', 'open', 'seem',
    'together', 'next', 'white', 'children', 'begin', 'got', 'walk', 'example', 'ease',
    'paper', 'group', 'always', 'music', 'those', 'both', 'mark', 'often', 'letter',
    'until', 'mile', 'river', 'car', 'feet', 'care', 'second', 'enough', 'plain',
    'girl', 'usual', 'young', 'ready', 'above', 'ever', 'red', 'list', 'though',
    'feel', 'talk', 'bird', 'soon', 'body', 'dog', 'family', 'direct', 'pose',
    'leave', 'song', 'measure', 'door', 'product', 'black', 'short', 'numeral',
    'class', 'wind', 'question', 'happen', 'complete', 'ship', 'area', 'half',
    'rock', 'order', 'fire', 'south', 'problem', 'piece', 'told', 'knew', 'pass',
    'since', 'top', 'whole', 'king', 'space', 'heard', 'best', 'hour', 'better',
    'true', 'during', 'hundred', 'five', 'remember', 'step', 'early', 'hold',
    'west', 'ground', 'interest', 'reach', 'fast', 'verb', 'sing', 'listen',
    'six', 'table', 'travel', 'less', 'morning', 'ten', 'simple', 'several',
    'vowel', 'toward', 'war', 'lay', 'against', 'pattern', 'slow', 'center',
    'love', 'person', 'money', 'serve', 'appear', 'road', 'map', 'rain', 'rule',
    'govern', 'pull', 'cold', 'notice', 'voice', 'unit', 'power', 'town', 'fine',
    'certain', 'fly', 'fall', 'lead', 'cry', 'dark', 'machine', 'note', 'wait',
    'plan', 'figure', 'star', 'box', 'noun', 'field', 'rest', 'correct', 'able',
    'pound', 'done', 'beauty', 'drive', 'stood', 'contain', 'front', 'teach',
    'week', 'final', 'gave', 'green', 'oh', 'quick', 'develop', 'ocean', 'warm',
    'free', 'minute', 'strong', 'special', 'mind', 'behind', 'clear', 'tail',
    'produce', 'fact', 'street', 'inch', 'multiply', 'nothing', 'course', 'stay',
    'wheel', 'full', 'force', 'blue', 'object', 'decide', 'surface', 'deep',
    'moon', 'island', 'foot', 'system', 'busy', 'test', 'record', 'boat',
    'common', 'gold', 'possible', 'plane', 'stead', 'dry', 'wonder', 'laugh',
    'thousand', 'ago', 'ran', 'check', 'game', 'shape', 'equate', 'hot', 'miss',
    'brought', 'heat', 'snow', 'tire', 'bring', 'yes', 'distant', 'fill', 'east',
    'paint', 'language', 'among', 'grand', 'ball', 'yet', 'wave', 'drop', 'heart',
    'am', 'present', 'heavy', 'dance', 'engine', 'position', 'arm', 'wide', 'sail',
    'material', 'size', 'vary', 'settle', 'speak', 'weight', 'general', 'ice',
    'matter', 'circle', 'pair', 'include', 'divide', 'syllable', 'felt', 'perhaps',
    'pick', 'sudden', 'count', 'square', 'reason', 'length', 'represent', 'art',
    'subject', 'region', 'energy', 'hunt', 'probable', 'bed', 'brother', 'egg',
    'ride', 'cell', 'believe', 'fraction', 'forest', 'sit', 'race', 'window',
    'store', 'summer', 'train', 'sleep', 'prove', 'lone', 'leg', 'exercise',
    'wall', 'catch', 'mount', 'wish', 'sky', 'board', 'joy', 'winter', 'sat',
    'written', 'wild', 'instrument', 'kept', 'glass', 'grass', 'cow', 'job',
    'edge', 'sign', 'visit', 'past', 'soft', 'fun', 'bright', 'gas', 'weather',
    'month', 'million', 'bear', 'finish', 'happy', 'hope', 'flower', 'clothe',
    'strange', 'gone', 'jump', 'baby', 'eight', 'village', 'meet', 'root',
    'buy', 'raise', 'solve', 'metal', 'whether', 'push', 'seven', 'paragraph',
    'third', 'shall', 'held', 'hair', 'describe', 'cook', 'floor', 'either',
    'result', 'burn', 'hill', 'safe', 'cat', 'century', 'consider', 'type',
    'law', 'bit', 'coast', 'copy', 'phrase', 'silent', 'tall', 'sand', 'soil',
    'roll', 'temperature', 'finger', 'industry', 'value', 'fight', 'lie', 'beat',
    'excite', 'natural', 'view', 'sense', 'ear', 'else', 'quite', 'broke', 'case',
    'middle', 'kill', 'son', 'lake', 'moment', 'scale', 'loud', 'spring', 'observe',
    'child', 'straight', 'consonant', 'nation', 'dictionary', 'milk', 'speed',
    'method', 'organ', 'pay', 'age', 'section', 'dress', 'cloud', 'surprise',
    'quiet', 'stone', 'tiny', 'climb', 'cool', 'design', 'poor', 'lot', 'experiment',
    'bottom', 'key', 'iron', 'single', 'stick', 'flat', 'twenty', 'skin', 'smile',
    'crease', 'hole', 'trade', 'melody', 'trip', 'office', 'receive', 'row',
    'mouth', 'exact', 'symbol', 'die', 'least', 'trouble', 'shout', 'except',
    'wrote', 'seed', 'tone', 'join', 'suggest', 'clean', 'break', 'lady', 'yard',
    'rise', 'bad', 'blow', 'oil', 'blood', 'touch', 'grew', 'cent', 'mix', 'team',
    'wire', 'cost', 'lost', 'brown', 'wear', 'garden', 'equal', 'sent', 'choose',
    'fell', 'fit', 'flow', 'fair', 'bank', 'collect', 'save', 'control', 'decimal',
    'gentle', 'woman', 'captain', 'practice', 'separate', 'difficult', 'doctor',
    'please', 'protect', 'noon', 'whose', 'locate', 'ring', 'character', 'insect',
    'caught', 'period', 'indicate', 'radio', 'spoke', 'atom', 'human', 'history',
    'effect', 'electric', 'expect', 'crop', 'modern', 'element', 'hit', 'student',
    'corner', 'party', 'supply', 'bone', 'rail', 'imagine', 'provide', 'agree',
    'thus', 'capital', 'chair', 'danger', 'fruit', 'rich', 'thick', 'soldier',
    'process', 'operate', 'guess', 'necessary', 'sharp', 'wing', 'create', 'neighbor',
    'wash', 'bat', 'rather', 'crowd', 'corn', 'compare', 'poem', 'string', 'bell',
    'depend', 'meat', 'rub', 'tube', 'famous', 'dollar', 'stream', 'fear', 'sight',
    'thin', 'triangle', 'planet', 'hurry', 'chief', 'colony', 'clock', 'mine',
    'tie', 'enter', 'major', 'fresh', 'search', 'send', 'yellow', 'gun', 'allow',
    'print', 'dead', 'spot', 'desert', 'suit', 'current', 'lift', 'rose', 'continue',
    'block', 'chart', 'hat', 'sell', 'success', 'company', 'subtract', 'event',
    'particular', 'deal', 'swim', 'term', 'opposite', 'wife', 'shoe', 'shoulder',
    'spread', 'arrange', 'camp', 'invent', 'cotton', 'born', 'determine', 'quart',
    'nine', 'truck', 'noise', 'level', 'chance', 'gather', 'shop', 'stretch',
    'throw', 'shine', 'property', 'column', 'molecule', 'select', 'wrong', 'gray',
    'repeat', 'require', 'broad', 'prepare', 'salt', 'nose', 'plural', 'anger',
    'claim', 'continent', 'oxygen', 'sugar', 'death', 'pretty', 'skill', 'women',
    'season', 'solution', 'magnet', 'silver', 'thank', 'branch', 'match', 'suffix',
    'especially', 'fig', 'afraid', 'huge', 'sister', 'steel', 'discuss', 'forward',
    'similar', 'guide', 'experience', 'score', 'apple', 'bought', 'led', 'pitch',
    'coat', 'mass', 'card', 'band', 'rope', 'slip', 'win', 'dream', 'evening',
    'condition', 'feed', 'tool', 'total', 'basic', 'smell', 'valley', 'nor',
    'double', 'seat', 'arrive', 'master', 'track', 'parent', 'shore', 'division',
    'sheet', 'substance', 'favor', 'connect', 'post', 'spend', 'chord', 'fat',
    'glad', 'original', 'share', 'station', 'dad', 'bread', 'charge', 'proper',
    'bar', 'offer', 'segment', 'slave', 'duck', 'instant', 'market', 'degree',
    'populate', 'chick', 'dear', 'enemy', 'reply', 'drink', 'occur', 'support',
    'speech', 'nature', 'range', 'steam', 'motion', 'path', 'liquid', 'log',
    'meant', 'quotient', 'teeth', 'shell', 'neck'
])


def parse_vtt_transcript(vtt_content):
    """
    Parse VTT subtitle file and extract word timings
    """
    lines = vtt_content.split('\n')
    segments = []

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Look for timestamp line
        if '-->' in line:
            # Parse timestamps
            time_parts = line.split('-->')
            if len(time_parts) == 2:
                start_time = parse_timestamp(time_parts[0].strip())
                end_time = parse_timestamp(time_parts[1].strip().split()[0])

                # Get text from next lines until empty line
                text_lines = []
                i += 1
                while i < len(lines) and lines[i].strip():
                    # Remove VTT formatting tags
                    text = re.sub(r'<[^>]+>', '', lines[i])
                    text_lines.append(text.strip())
                    i += 1

                text = ' '.join(text_lines)
                if text:
                    segments.append({
                        'start': start_time,
                        'end': end_time,
                        'text': text
                    })

        i += 1

    return segments


def parse_timestamp(timestamp):
    """Convert VTT timestamp to seconds"""
    # Format: HH:MM:SS.mmm or MM:SS.mmm
    parts = timestamp.split(':')

    if len(parts) == 3:
        hours, minutes, seconds = parts
        return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    elif len(parts) == 2:
        minutes, seconds = parts
        return int(minutes) * 60 + float(seconds)
    else:
        return float(parts[0])


def transcribe_with_whisper(audio_path):
    """
    Use Whisper to transcribe and get word-level timestamps
    """
    print("Loading Whisper model...")
    model = whisper.load_model("base")

    print("Transcribing audio...")
    result = model.transcribe(
        audio_path,
        word_timestamps=True,
        verbose=False
    )

    return result


def process_transcript(video_info, num_words=100, use_common_words=False):
    """
    Process transcript and extract top words with timestamps

    Args:
        video_info: Video information dict
        num_words: Number of words to extract
        use_common_words: If True, filter by common English words

    Returns:
        List of dicts with word, start, end times
    """
    transcript = video_info.get('transcript')

    # Try to use VTT transcript first
    word_timings = []

    if transcript:
        print("Processing VTT transcript...")
        segments = parse_vtt_transcript(transcript)

        # Extract words from segments
        for segment in segments:
            words = segment['text'].split()
            duration = segment['end'] - segment['start']
            time_per_word = duration / len(words) if words else 0

            for i, word in enumerate(words):
                # Clean word
                clean_word = re.sub(r'[^\w\s]', '', word.lower())
                if clean_word:
                    start = segment['start'] + (i * time_per_word)
                    end = start + time_per_word
                    word_timings.append({
                        'word': clean_word,
                        'start': start,
                        'end': end
                    })

    # If no VTT transcript or failed, use Whisper
    if not word_timings:
        print("Using Whisper for transcription (this may take a few minutes)...")
        result = transcribe_with_whisper(video_info['audio_path'])

        for segment in result.get('segments', []):
            for word_data in segment.get('words', []):
                clean_word = re.sub(r'[^\w\s]', '', word_data['word'].lower()).strip()
                if clean_word:
                    word_timings.append({
                        'word': clean_word,
                        'start': word_data['start'],
                        'end': word_data['end']
                    })

    if not word_timings:
        return []

    # Count word frequencies
    word_freq = Counter([w['word'] for w in word_timings])

    # Filter by common words if requested
    if use_common_words:
        word_freq = {w: c for w, c in word_freq.items() if w in COMMON_WORDS}

    # Get top N words
    top_words = [w for w, _ in word_freq.most_common(num_words)]

    # Get first occurrence of each top word with timing
    result = []
    seen = set()

    for timing in word_timings:
        word = timing['word']
        if word in top_words and word not in seen:
            result.append(timing)
            seen.add(word)

            if len(result) >= num_words:
                break

    # Sort by word alphabetically
    result.sort(key=lambda x: x['word'])

    return result
