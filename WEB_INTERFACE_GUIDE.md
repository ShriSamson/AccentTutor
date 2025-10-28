# Web Interface Guide

## Starting the Web Application

```bash
python app.py
```

The server will automatically:
1. Find an available port starting from 5000
2. Start the Flask development server
3. Open your default web browser to the app URL

You'll see output like:

```
============================================================
ACCENT TUTOR WEB APPLICATION
============================================================

✨ Server started at:
   http://localhost:5000
   http://127.0.0.1:5000
   http://192.168.1.100:5000 (network access)

📝 Press Ctrl+C to stop the server
============================================================

🌐 Opened browser to http://localhost:5000
```

If port 5000 is already in use, it will automatically try 5001, 5002, etc. until it finds an available port. Your browser will open to whatever port was selected.

## Using the Interface

### 1. Home Page (/)

The main page presents a user-friendly form with the following fields:

#### **YouTube URL** (Required)
- Enter any YouTube video URL
- Example: `https://www.youtube.com/watch?v=dQw4w9WgXcQ`
- Best results with videos that have clear speech

#### **Number of Words**
- Default: 100
- Range: 10-500
- How many unique words to extract from the video

#### **Audio Context**
- **Before**: Seconds of audio before the target word (default: 6.0)
- **After**: Seconds of audio after the target word (default: 2.0)
- Longer context helps understand natural speech patterns

#### **Options**

**Phoneme Mode** (Checkbox)
- When enabled: Organizes words by IPA phonetic sounds
- Recommended for systematic accent learning
- Shows vowels, consonants, and diphthongs separately

**Common Words Only** (Checkbox)
- When enabled: Filters to most common English words
- When disabled: Uses most frequent words from the video

### 2. Processing Page (/status/{job_id})

After submitting the form, you'll see a real-time progress page showing:

- **Progress Bar**: Visual indicator of completion (0-100%)
- **Status Icon**: Changes as processing progresses
- **Current Stage**: Which step is being executed
  - 📥 Downloading video
  - 📝 Processing transcript
  - ✂️ Extracting audio clips
  - 🎨 Generating webpage

The page automatically updates every 2 seconds using AJAX polling.

### 3. Results Page (/result/{job_id})

Once processing completes, you'll be automatically redirected to your generated accent learning interface.

## Generated Output

Each processing job creates a unique directory in `output/` containing:

```
output/job_TIMESTAMP_JOBID/
├── index.html          # Interactive learning interface
├── audio/              # Original video audio
│   └── VIDEO_ID.wav
└── clips/              # Individual word clips
    ├── word1_timestamp.wav
    ├── word2_timestamp.wav
    └── ...
```

## API Endpoints

The web app provides several endpoints:

- `GET /` - Main form page
- `POST /process` - Submit video for processing
- `GET /status/{job_id}` - View processing status page
- `GET /api/status/{job_id}` - JSON API for status polling
- `GET /result/{job_id}` - View completed results
- `GET /output/{path}` - Serve generated files

## Background Processing

The app uses threading to process videos in the background:

1. Form submission creates a unique job ID
2. Processing runs in a separate thread
3. Status page polls the API for updates
4. When complete, results are available at `/result/{job_id}`

## Tips for Best Results

1. **Choose clear videos**: Podcasts, interviews, and presentations work best
2. **Enable Phoneme Mode**: More effective for accent learning
3. **Adjust context timing**:
   - Longer context (8-10s) for conversation flow
   - Shorter context (3-4s) for focused word practice
4. **Use Common Words**: Gets you practical, frequently-used vocabulary
5. **Start with 50-100 words**: Good balance between coverage and processing time

## Troubleshooting

**Port already in use:**
The app automatically finds an available port, so this shouldn't be an issue. If you see a warning message like "Port 5000 was in use, using port 5001 instead", just use the displayed port number.

To manually kill a process on a specific port:
```bash
# Find and kill process on port 5000
lsof -ti:5000 | xargs kill
```

**Processing fails:**
- Check that ffmpeg is installed: `ffmpeg -version`
- Ensure the YouTube URL is valid
- Some videos may not have transcripts available

**Slow processing:**
- First run downloads Whisper AI models (several GB)
- Subsequent runs are much faster
- Processing time depends on video length

## Architecture

```
User Browser
    ↓ (POST form)
Flask App (app.py)
    ↓ (Background thread)
Processing Pipeline:
    1. youtube_downloader.py
    2. transcript_processor.py
    3. audio_clipper.py
    4. phoneme_extractor.py (if phoneme mode)
    5. web_generator.py
    ↓
Generated Output
    ↓ (Served via Flask)
User Browser (Results)
```

## Security Notes

- The app runs on `0.0.0.0:5000` (accessible on local network)
- For production use, add authentication
- Consider rate limiting for public deployments
- Generated files are accessible to anyone with the URL

## Development Mode

The app runs in debug mode by default:
- Auto-reloads on code changes
- Detailed error pages
- Not suitable for production

For production, use a WSGI server like Gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 app:app
```
