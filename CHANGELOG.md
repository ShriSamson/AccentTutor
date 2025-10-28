# Changelog

## Latest Updates

### Automatic Browser Opening (2025-10-28)

**Problem:** Users had to manually copy/paste URL from terminal into browser.

**Solution:** App automatically opens default browser after server starts.

**Changes:**
- Added `webbrowser` module import
- Created `open_browser()` function that opens browser after 1.5s delay (app.py:238-258)
- Background thread opens browser while server starts
- Graceful error handling if browser can't be opened
- Works with any detected port (5000, 5001, etc.)

**User Experience:**
```bash
$ python app.py

============================================================
ACCENT TUTOR WEB APPLICATION
============================================================

✨ Server started at:
   http://localhost:5001

📝 Press Ctrl+C to stop the server
============================================================

🌐 Opened browser to http://localhost:5001
```

Browser automatically opens 1.5 seconds after server starts, ensuring Flask is ready to handle requests.

### Automatic Port Detection (2025-10-28)

**Problem:** Flask app was hardcoded to port 5000, causing conflicts when port was already in use.

**Solution:** Added intelligent port detection that automatically finds an available port.

**Changes:**
- Added `find_available_port()` function in app.py (app.py:212-233)
- App now tries ports 5000-5099 until finding an available one
- Enhanced startup messages showing:
  - Warning if default port 5000 was in use
  - Multiple access URLs (localhost, 127.0.0.1, network IP)
  - Clear instructions for stopping server
- Created test suite (test_app.py) to verify functionality

**User Experience:**
```bash
$ python app.py

============================================================
ACCENT TUTOR WEB APPLICATION
============================================================

⚠️  Port 5000 was in use, using port 5001 instead

✨ Server started at:
   http://localhost:5001
   http://127.0.0.1:5001
   http://192.168.1.100:5001 (network access)

📝 Press Ctrl+C to stop the server
============================================================
```

### Extended Audio Context (2025-10-28)

**Problem:** Audio clips were too short (100ms) to understand natural speech patterns.

**Solution:** Extended clips to include 6 seconds before and 2 seconds after target word.

**Changes:**
- Modified audio_clipper.py to accept configurable padding (audio_clipper.py:9-47)
- Added `--context-before` and `--context-after` CLI arguments
- Updated web form to allow context customization
- Default: 6 seconds before, 2 seconds after

**Benefits:**
- Hear complete sentences and context
- Learn natural intonation and rhythm
- Understand coarticulation effects
- More realistic accent practice

### Phoneme Mode (2025-10-28)

**Problem:** Word lists don't systematically cover all phonetic sounds.

**Solution:** Created phoneme-based organization using IPA transcription.

**Changes:**
- Created phoneme_extractor.py with 40 phoneme categories
- Added eng-to-ipa library for IPA conversion
- New web template showing words grouped by phonetic sounds
- Filter by vowels, consonants, or diphthongs
- Coverage tracking shows which sounds are learned

**Features:**
- 16 vowels and diphthongs (i, ɪ, ɛ, æ, eɪ, aɪ, etc.)
- 24 consonants (stops, fricatives, nasals, liquids)
- IPA transcription for each word
- Visual organization by sound type

### Web Interface (2025-10-28)

**Problem:** Command-line interface was difficult for non-technical users.

**Solution:** Built complete Flask web application with modern UI.

**Changes:**
- Created app.py with Flask backend
- Built responsive HTML templates (index.html, status.html)
- Real-time progress tracking via AJAX polling
- Background processing with threading
- Job management system with unique IDs

**Features:**
- User-friendly form for all parameters
- Live progress updates every 2 seconds
- Stage-by-stage visualization
- Error handling and display
- Direct links to generated lessons
- Network access support

## File Structure

```
AccentTutor/
├── app.py                      # Flask web application
├── main.py                     # CLI interface
├── youtube_downloader.py       # Video/audio download
├── transcript_processor.py     # Transcript extraction
├── audio_clipper.py           # Audio clip generation
├── phoneme_extractor.py       # IPA phoneme analysis
├── web_generator.py           # HTML generation
├── test_app.py                # Test suite
├── templates/
│   ├── index.html             # Main form
│   └── status.html            # Progress page
├── output/                    # Generated lessons
├── requirements.txt           # Python dependencies
├── README.md                  # Main documentation
├── WEB_INTERFACE_GUIDE.md    # Detailed web guide
└── CHANGELOG.md              # This file

## Dependencies

### Python Packages
- flask>=3.0.0 - Web framework
- yt-dlp>=2024.0.0 - YouTube download
- pydub>=0.25.1 - Audio processing
- openai-whisper>=20231117 - Speech recognition
- numpy>=1.24.0 - Array operations
- jinja2>=3.1.0 - Template rendering
- tqdm>=4.65.0 - Progress bars
- eng-to-ipa>=0.0.2 - Phonetic transcription

### System Requirements
- ffmpeg - Audio/video processing
- Python 3.8+ - Runtime environment

## Version History

### v2.0.0 (2025-10-28)
- Added web interface
- Added phoneme mode
- Extended audio context
- Automatic port detection
- Real-time progress tracking

### v1.0.0 (Initial)
- Basic CLI functionality
- YouTube video download
- Word extraction
- Audio clip generation
- Simple HTML output

## Future Enhancements

### Planned Features
- Multiple accent comparison (side-by-side)
- Custom word lists upload
- Export to Anki flashcards
- Pronunciation scoring with AI
- Waveform visualization
- Playback speed control
- Bookmarking favorite words
- User accounts and progress tracking
- Mobile app (React Native)

### Technical Improvements
- WebSocket for real-time progress (replace polling)
- Database for job persistence
- Caching of processed videos
- Batch processing queue
- Docker containerization
- API documentation with Swagger
- Unit test coverage
- CI/CD pipeline

## Contributing

Areas where contributions are welcome:
1. Support for more languages (not just English)
2. Better phoneme detection algorithms
3. UI/UX improvements
4. Mobile responsiveness
5. Accessibility features
6. Performance optimization
7. Documentation improvements

## License

MIT License - Free to use, modify, and distribute.
