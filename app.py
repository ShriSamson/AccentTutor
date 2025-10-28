#!/usr/bin/env python3
"""
Flask web application for Accent Tutor
"""
from flask import Flask, render_template, request, redirect, url_for, jsonify, send_from_directory
import os
import socket
import threading
import uuid
import webbrowser
import time
from pathlib import Path
from datetime import datetime

from youtube_downloader import download_video
from transcript_processor import process_transcript
from audio_clipper import extract_word_clips
from web_generator import generate_webpage
from phoneme_extractor import categorize_words_by_phoneme, get_phoneme_coverage

app = Flask(__name__)
app.config['OUTPUT_BASE'] = 'output'

# Store processing status
processing_jobs = {}


class ProcessingJob:
    def __init__(self, job_id):
        self.job_id = job_id
        self.status = "starting"
        self.progress = 0
        self.message = "Initializing..."
        self.error = None
        self.output_dir = None
        self.completed = False


def process_video(job_id, url, params):
    """Background task to process video"""
    job = processing_jobs[job_id]

    try:
        # Create output directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = Path(app.config['OUTPUT_BASE']) / f"job_{timestamp}_{job_id[:8]}"
        output_dir.mkdir(parents=True, exist_ok=True)

        audio_dir = output_dir / "audio"
        audio_dir.mkdir(exist_ok=True)

        clips_dir = output_dir / "clips"
        clips_dir.mkdir(exist_ok=True)

        job.output_dir = str(output_dir)

        # Step 1: Download video
        job.status = "downloading"
        job.progress = 10
        job.message = "Downloading video and transcript..."

        video_info = download_video(url, str(audio_dir))
        if not video_info:
            raise Exception("Failed to download video")

        # Step 2: Process transcript
        job.status = "processing"
        job.progress = 30
        job.message = "Processing transcript..."

        word_data = process_transcript(
            video_info,
            num_words=params['num_words'],
            use_common_words=params['common_words']
        )

        if not word_data:
            raise Exception("Failed to process transcript")

        # Step 3: Extract clips
        job.status = "extracting"
        job.progress = 50
        job.message = f"Extracting {len(word_data)} audio clips..."

        clips_data = extract_word_clips(
            video_info['audio_path'],
            word_data,
            str(clips_dir),
            padding_before=params['context_before'],
            padding_after=params['context_after']
        )

        # Step 4: Generate webpage
        job.status = "generating"
        job.progress = 80
        job.message = "Generating webpage..."

        if params['phoneme_mode']:
            phoneme_data = categorize_words_by_phoneme(clips_data)
            coverage = get_phoneme_coverage(clips_data)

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

        # Complete
        job.status = "completed"
        job.progress = 100
        job.message = "Processing complete!"
        job.completed = True

    except Exception as e:
        job.status = "error"
        job.error = str(e)
        job.message = f"Error: {str(e)}"


@app.route('/')
def index():
    """Main page with input form"""
    return render_template('index.html')


@app.route('/process', methods=['POST'])
def process():
    """Start processing a video"""
    url = request.form.get('url', '').strip()

    if not url:
        return render_template('index.html', error="Please provide a YouTube URL")

    # Get parameters with defaults
    params = {
        'num_words': int(request.form.get('num_words', 100)),
        'common_words': request.form.get('common_words') == 'on',
        'phoneme_mode': request.form.get('phoneme_mode') == 'on',
        'context_before': float(request.form.get('context_before', 6.0)),
        'context_after': float(request.form.get('context_after', 2.0))
    }

    # Create job
    job_id = str(uuid.uuid4())
    job = ProcessingJob(job_id)
    processing_jobs[job_id] = job

    # Start background processing
    thread = threading.Thread(target=process_video, args=(job_id, url, params))
    thread.daemon = True
    thread.start()

    return redirect(url_for('status', job_id=job_id))


@app.route('/status/<job_id>')
def status(job_id):
    """Show processing status"""
    if job_id not in processing_jobs:
        return "Job not found", 404

    job = processing_jobs[job_id]
    return render_template('status.html', job=job, job_id=job_id)


@app.route('/api/status/<job_id>')
def api_status(job_id):
    """API endpoint for status updates"""
    if job_id not in processing_jobs:
        return jsonify({'error': 'Job not found'}), 404

    job = processing_jobs[job_id]
    return jsonify({
        'status': job.status,
        'progress': job.progress,
        'message': job.message,
        'error': job.error,
        'completed': job.completed,
        'output_dir': job.output_dir
    })


@app.route('/result/<job_id>')
def result(job_id):
    """Show results"""
    if job_id not in processing_jobs:
        return "Job not found", 404

    job = processing_jobs[job_id]

    if not job.completed:
        return redirect(url_for('status', job_id=job_id))

    # Redirect to the generated HTML
    output_dir = Path(job.output_dir)
    return redirect(url_for('serve_output', path=f"{output_dir.name}/index.html"))


@app.route('/output/<path:path>')
def serve_output(path):
    """Serve generated files"""
    return send_from_directory(app.config['OUTPUT_BASE'], path)


def find_available_port(start_port=5000, max_attempts=100):
    """
    Find an available port starting from start_port

    Args:
        start_port: Port to start checking from
        max_attempts: Maximum number of ports to try

    Returns:
        Available port number or None if none found
    """
    for port in range(start_port, start_port + max_attempts):
        try:
            # Try to bind to the port
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('0.0.0.0', port))
                return port
        except OSError:
            # Port is in use, try next one
            continue

    return None


def open_browser(port, delay=1.5):
    """
    Open the default web browser to the app URL after a delay

    Args:
        port: Port number the server is running on
        delay: Seconds to wait before opening browser
    """
    def _open():
        time.sleep(delay)
        url = f'http://localhost:{port}'
        try:
            webbrowser.open(url)
            print(f"🌐 Opened browser to {url}")
        except Exception as e:
            print(f"⚠️  Could not open browser automatically: {e}")
            print(f"   Please open {url} manually")

    thread = threading.Thread(target=_open)
    thread.daemon = True
    thread.start()


if __name__ == '__main__':
    # Create output directory
    Path(app.config['OUTPUT_BASE']).mkdir(exist_ok=True)

    # Check if this is the reloader subprocess
    # Flask's reloader spawns a subprocess, we only want to show startup banner once
    is_reloader = os.environ.get('WERKZEUG_RUN_MAIN') == 'true'

    # Find available port (only in parent process to avoid race conditions)
    if not is_reloader:
        port = find_available_port(start_port=5000)

        if port is None:
            print("\n" + "=" * 60)
            print("ERROR: Could not find an available port")
            print("Please free up some ports and try again")
            print("=" * 60)
            exit(1)

        # Store port in environment for reloader subprocess
        os.environ['ACCENT_TUTOR_PORT'] = str(port)

        print("\n" + "=" * 60)
        print("ACCENT TUTOR WEB APPLICATION")
        print("=" * 60)

        if port != 5000:
            print(f"\n⚠️  Port 5000 was in use, using port {port} instead")

        print(f"\n✨ Starting server on port {port}...")
        print(f"   Open: http://localhost:{port}")

        # Try to get local IP for network access
        try:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            if local_ip and local_ip != '127.0.0.1':
                print(f"   Network: http://{local_ip}:{port}")
        except:
            pass

        print("\n📝 Press Ctrl+C to stop the server")
        print("=" * 60 + "\n")

        # Open browser automatically (only from main process)
        open_browser(port)
    else:
        # Reloader subprocess - get port from environment
        port = int(os.environ.get('ACCENT_TUTOR_PORT', '5000'))

    # Start Flask server
    try:
        app.run(debug=True, host='0.0.0.0', port=port, use_reloader=True)
    except OSError as e:
        if "Address already in use" in str(e):
            if not is_reloader:
                print(f"\n❌ Error: Port {port} is already in use by another process")
                print(f"   Please close other instances of this app or use a different port\n")
            exit(1)
        else:
            raise
