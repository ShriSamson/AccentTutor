#!/usr/bin/env python3
"""
Test script for Accent Tutor web app
"""
import socket
import sys


def test_port_finding():
    """Test that port finding works correctly"""
    print("Testing port finding functionality...")

    def find_available_port(start_port=5000, max_attempts=100):
        for port in range(start_port, start_port + max_attempts):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(('0.0.0.0', port))
                    return port
            except OSError:
                continue
        return None

    # Test 1: Find port starting from 5000
    port = find_available_port(5000)
    if port is None:
        print("❌ Failed: Could not find any available port")
        return False

    print(f"✅ Found available port: {port}")

    # Test 2: Verify we can actually bind to it
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('0.0.0.0', port))
            print(f"✅ Successfully bound to port {port}")
    except OSError as e:
        print(f"❌ Failed to bind to port {port}: {e}")
        return False

    return True


def test_imports():
    """Test that all required modules can be imported"""
    print("\nTesting module imports...")

    try:
        import flask
        print("✅ Flask imported successfully")
    except ImportError:
        print("❌ Flask not installed. Run: pip install flask")
        return False

    try:
        import webbrowser
        print("✅ Webbrowser module available")
    except ImportError:
        print("❌ Webbrowser module not available")
        return False

    try:
        from youtube_downloader import download_video
        from transcript_processor import process_transcript
        from audio_clipper import extract_word_clips
        from web_generator import generate_webpage
        from phoneme_extractor import categorize_words_by_phoneme
        print("✅ All Accent Tutor modules imported successfully")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

    return True


def test_templates():
    """Test that template files exist"""
    print("\nTesting template files...")

    from pathlib import Path

    templates = ['templates/index.html', 'templates/status.html']
    all_exist = True

    for template in templates:
        if Path(template).exists():
            print(f"✅ {template} exists")
        else:
            print(f"❌ {template} not found")
            all_exist = False

    return all_exist


def test_output_dir():
    """Test that output directory can be created"""
    print("\nTesting output directory...")

    from pathlib import Path

    output_dir = Path('output')
    try:
        output_dir.mkdir(exist_ok=True)
        print("✅ Output directory created/exists")
        return True
    except Exception as e:
        print(f"❌ Failed to create output directory: {e}")
        return False


def main():
    print("=" * 60)
    print("ACCENT TUTOR - WEB APP TEST SUITE")
    print("=" * 60)

    tests = [
        ("Port Finding", test_port_finding),
        ("Module Imports", test_imports),
        ("Template Files", test_templates),
        ("Output Directory", test_output_dir),
    ]

    results = []
    for name, test_func in tests:
        result = test_func()
        results.append((name, result))

    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)

    all_passed = True
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
        if not result:
            all_passed = False

    print("=" * 60)

    if all_passed:
        print("\n🎉 All tests passed! The app is ready to run.")
        print("Start the app with: python app.py")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
