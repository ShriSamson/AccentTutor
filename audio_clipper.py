"""
Audio clip extraction from video
"""
from pathlib import Path
from pydub import AudioSegment
from tqdm import tqdm


def extract_word_clips(audio_path, word_data, output_dir, padding_before=6.0, padding_after=2.0):
    """
    Extract audio clips for each word with context

    Args:
        audio_path: Path to the full audio file
        word_data: List of dicts with word, start, end
        output_dir: Directory to save clips
        padding_before: Seconds of context before the word (default: 6.0)
        padding_after: Seconds of context after the word (default: 2.0)

    Returns:
        List of dicts with word, clip_path, start, end
    """
    print(f"Loading audio file: {audio_path}")

    # Load the full audio
    try:
        audio = AudioSegment.from_wav(audio_path)
    except Exception as e:
        print(f"Error loading audio: {e}")
        # Try with ffmpeg
        audio = AudioSegment.from_file(audio_path)

    clips_data = []
    output_path = Path(output_dir)

    print(f"Extracting {len(word_data)} word clips...")
    print(f"Context: {padding_before}s before word, {padding_after}s after word")

    for word_info in tqdm(word_data):
        word = word_info['word']
        start_ms = int(word_info['start'] * 1000)
        end_ms = int(word_info['end'] * 1000)

        # Add context padding (convert seconds to milliseconds)
        padding_before_ms = int(padding_before * 1000)
        padding_after_ms = int(padding_after * 1000)
        start_ms = max(0, start_ms - padding_before_ms)
        end_ms = min(len(audio), end_ms + padding_after_ms)

        # Extract clip
        clip = audio[start_ms:end_ms]

        # Save clip
        clip_filename = f"{word}_{int(word_info['start'])}.wav"
        clip_path = output_path / clip_filename

        # Export as WAV
        clip.export(str(clip_path), format='wav')

        clips_data.append({
            'word': word,
            'clip_path': f"clips/{clip_filename}",
            'start': word_info['start'],
            'end': word_info['end']
        })

    print(f"Extracted {len(clips_data)} clips")
    return clips_data
