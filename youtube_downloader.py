"""
YouTube video and transcript downloader
"""
import json
import os
from pathlib import Path
import yt_dlp


def download_video(url, output_dir):
    """
    Download YouTube video audio and transcript

    Args:
        url: YouTube video URL
        output_dir: Directory to save files

    Returns:
        dict with video info including audio_path, transcript, title, etc.
    """
    output_path = Path(output_dir)

    ydl_opts = {
        'format': 'bestaudio/best',
        'writeautomaticsub': True,
        'writesubtitles': True,
        'subtitleslangs': ['en'],
        'skip_download': False,
        'outtmpl': str(output_path / '%(id)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
        }],
        'quiet': False,
        'no_warnings': False,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"Downloading: {url}")
            info = ydl.extract_info(url, download=True)

            video_id = info['id']
            title = info['title']

            # Find the downloaded audio file
            audio_path = output_path / f"{video_id}.wav"

            # Get subtitles/transcript
            transcript = None
            subtitles = info.get('subtitles', {}) or info.get('automatic_captions', {})

            # Try to get English subtitles
            if 'en' in subtitles:
                subtitle_data = subtitles['en']
                # Download subtitle file if needed
                for sub_format in subtitle_data:
                    if 'url' in sub_format:
                        # yt-dlp should have already downloaded it
                        pass

            # Look for downloaded subtitle files
            for ext in ['.en.vtt', '.en.srt', '.vtt', '.srt']:
                sub_file = output_path / f"{video_id}{ext}"
                if sub_file.exists():
                    with open(sub_file, 'r', encoding='utf-8') as f:
                        transcript = f.read()
                    break

            if not audio_path.exists():
                print(f"Warning: Audio file not found at {audio_path}")
                # Try to find any wav file
                wav_files = list(output_path.glob("*.wav"))
                if wav_files:
                    audio_path = wav_files[0]
                    print(f"Using: {audio_path}")

            return {
                'video_id': video_id,
                'title': title,
                'audio_path': str(audio_path),
                'transcript': transcript,
                'url': url,
                'duration': info.get('duration', 0)
            }

    except Exception as e:
        print(f"Error downloading video: {e}")
        return None
