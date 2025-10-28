#!/usr/bin/env python3
"""
Accent Tutor - Learn accents from YouTube videos
"""
import argparse
import os
import sys
from pathlib import Path

from youtube_downloader import download_video
from transcript_processor import process_transcript
from audio_clipper import extract_word_clips
from web_generator import generate_webpage
from phoneme_extractor import categorize_words_by_phoneme, get_phoneme_coverage


def main():
    parser = argparse.ArgumentParser(
        description="Create an accent learning tool from YouTube videos"
    )
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument(
        "-o", "--output",
        default="output",
        help="Output directory (default: output)"
    )
    parser.add_argument(
        "-n", "--num-words",
        type=int,
        default=100,
        help="Number of top words to extract (default: 100)"
    )
    parser.add_argument(
        "--common-words",
        action="store_true",
        help="Filter by most common English words instead of video frequency"
    )
    parser.add_argument(
        "--phoneme-mode",
        action="store_true",
        help="Organize by phonetic sounds (IPA) instead of words"
    )
    parser.add_argument(
        "--context-before",
        type=float,
        default=6.0,
        help="Seconds of audio context before the word (default: 6.0)"
    )
    parser.add_argument(
        "--context-after",
        type=float,
        default=2.0,
        help="Seconds of audio context after the word (default: 2.0)"
    )

    args = parser.parse_args()

    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(exist_ok=True)

    audio_dir = output_dir / "audio"
    audio_dir.mkdir(exist_ok=True)

    clips_dir = output_dir / "clips"
    clips_dir.mkdir(exist_ok=True)

    print("=" * 60)
    print("ACCENT TUTOR")
    print("=" * 60)

    # Step 1: Download video
    print("\n[1/4] Downloading video and transcript...")
    video_info = download_video(args.url, str(audio_dir))

    if not video_info:
        print("Error: Failed to download video")
        sys.exit(1)

    # Step 2: Process transcript
    print("\n[2/4] Processing transcript...")
    word_data = process_transcript(
        video_info,
        num_words=args.num_words,
        use_common_words=args.common_words
    )

    if not word_data:
        print("Error: Failed to process transcript")
        sys.exit(1)

    print(f"Found {len(word_data)} words to extract")

    # Step 3: Extract audio clips
    print("\n[3/4] Extracting audio clips...")
    clips_data = extract_word_clips(
        video_info['audio_path'],
        word_data,
        str(clips_dir),
        padding_before=args.context_before,
        padding_after=args.context_after
    )

    # Step 4: Generate webpage
    print("\n[4/4] Generating webpage...")

    if args.phoneme_mode:
        # Organize by phonemes
        print("Organizing by phonetic sounds...")
        phoneme_data = categorize_words_by_phoneme(clips_data)
        coverage = get_phoneme_coverage(clips_data)

        print(f"Coverage: {coverage['covered']}/{coverage['total']} phonemes ({coverage['coverage_percent']:.1f}%)")

        webpage_path = generate_webpage(
            clips_data,
            str(output_dir),
            video_info,
            phoneme_mode=True,
            phoneme_data=phoneme_data,
            coverage=coverage
        )
    else:
        webpage_path = generate_webpage(
            clips_data,
            str(output_dir),
            video_info
        )

    print("\n" + "=" * 60)
    print(f"✓ Complete! Open: {webpage_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
