"""
Web page generator for accent learning interface
"""
from pathlib import Path
from jinja2 import Template
from phoneme_extractor import PHONEME_CATEGORIES


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Accent Tutor - {{ video_title }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
        }

        header {
            background: white;
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }

        h1 {
            color: #333;
            font-size: 2.5em;
            margin-bottom: 10px;
        }

        .subtitle {
            color: #666;
            font-size: 1.1em;
        }

        .video-link {
            display: inline-block;
            margin-top: 10px;
            color: #667eea;
            text-decoration: none;
            font-weight: 500;
        }

        .video-link:hover {
            text-decoration: underline;
        }

        .stats {
            display: flex;
            gap: 20px;
            margin-top: 15px;
            flex-wrap: wrap;
        }

        .stat {
            background: #f5f5f5;
            padding: 10px 20px;
            border-radius: 8px;
            font-size: 0.9em;
        }

        .stat strong {
            color: #667eea;
        }

        .controls {
            background: white;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
            align-items: center;
        }

        .search-box {
            flex: 1;
            min-width: 250px;
        }

        .search-box input {
            width: 100%;
            padding: 12px 20px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 1em;
            transition: border-color 0.3s;
        }

        .search-box input:focus {
            outline: none;
            border-color: #667eea;
        }

        .word-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 20px;
        }

        .word-card {
            background: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            transition: transform 0.2s, box-shadow 0.2s;
        }

        .word-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 25px rgba(0,0,0,0.15);
        }

        .word-card.hidden {
            display: none;
        }

        .word {
            font-size: 1.8em;
            font-weight: 600;
            color: #333;
            margin-bottom: 15px;
        }

        .timestamp {
            font-size: 0.85em;
            color: #999;
            margin-bottom: 12px;
        }

        .audio-player {
            width: 100%;
            margin-top: 10px;
        }

        .play-btn {
            width: 100%;
            padding: 12px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            transition: opacity 0.2s;
        }

        .play-btn:hover {
            opacity: 0.9;
        }

        .play-btn:active {
            transform: scale(0.98);
        }

        .no-results {
            text-align: center;
            padding: 60px 20px;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            display: none;
        }

        .no-results.show {
            display: block;
        }

        .no-results h2 {
            color: #666;
            font-size: 1.5em;
        }

        footer {
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: white;
            opacity: 0.9;
        }

        @media (max-width: 768px) {
            h1 {
                font-size: 1.8em;
            }

            .word-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Accent Tutor</h1>
            <div class="subtitle">{{ video_title }}</div>
            <a href="{{ video_url }}" target="_blank" class="video-link">Watch original video →</a>
            <div class="stats">
                <div class="stat"><strong>{{ word_count }}</strong> unique words</div>
                <div class="stat"><strong>{{ duration }}</strong> video duration</div>
            </div>
        </header>

        <div class="controls">
            <div class="search-box">
                <input type="text" id="searchInput" placeholder="Search words..." />
            </div>
        </div>

        <div class="word-grid" id="wordGrid">
            {% for clip in clips %}
            <div class="word-card" data-word="{{ clip.word }}">
                <div class="word">{{ clip.word }}</div>
                <div class="timestamp">{{ clip.timestamp }}</div>
                <button class="play-btn" onclick="playAudio('{{ clip.clip_path }}', this)">
                    ▶ Play
                </button>
            </div>
            {% endfor %}
        </div>

        <div class="no-results" id="noResults">
            <h2>No words found</h2>
            <p>Try a different search term</p>
        </div>

        <footer>
            <p>Made with Accent Tutor • Learn accents from real speech</p>
        </footer>
    </div>

    <script>
        // Audio playback
        let currentAudio = null;
        let currentButton = null;

        function playAudio(path, button) {
            // Stop current audio if playing
            if (currentAudio) {
                currentAudio.pause();
                currentAudio.currentTime = 0;
                if (currentButton) {
                    currentButton.textContent = '▶ Play';
                }
            }

            // Play new audio
            currentAudio = new Audio(path);
            currentButton = button;
            button.textContent = '⏸ Playing...';

            currentAudio.play();

            currentAudio.onended = function() {
                button.textContent = '▶ Play';
            };
        }

        // Search functionality
        const searchInput = document.getElementById('searchInput');
        const wordGrid = document.getElementById('wordGrid');
        const noResults = document.getElementById('noResults');

        searchInput.addEventListener('input', function(e) {
            const searchTerm = e.target.value.toLowerCase().trim();
            const cards = wordGrid.querySelectorAll('.word-card');
            let visibleCount = 0;

            cards.forEach(card => {
                const word = card.dataset.word.toLowerCase();
                if (word.includes(searchTerm)) {
                    card.classList.remove('hidden');
                    visibleCount++;
                } else {
                    card.classList.add('hidden');
                }
            });

            if (visibleCount === 0 && searchTerm !== '') {
                noResults.classList.add('show');
                wordGrid.style.display = 'none';
            } else {
                noResults.classList.remove('show');
                wordGrid.style.display = 'grid';
            }
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', function(e) {
            if (e.key === '/' && e.target !== searchInput) {
                e.preventDefault();
                searchInput.focus();
            }
        });
    </script>
</body>
</html>
"""


PHONEME_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Accent Tutor - Phonemes - {{ video_title }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
        }

        header {
            background: white;
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }

        h1 {
            color: #333;
            font-size: 2.5em;
            margin-bottom: 10px;
        }

        .subtitle {
            color: #666;
            font-size: 1.1em;
        }

        .video-link {
            display: inline-block;
            margin-top: 10px;
            color: #667eea;
            text-decoration: none;
            font-weight: 500;
        }

        .video-link:hover {
            text-decoration: underline;
        }

        .stats {
            display: flex;
            gap: 20px;
            margin-top: 15px;
            flex-wrap: wrap;
        }

        .stat {
            background: #f5f5f5;
            padding: 10px 20px;
            border-radius: 8px;
            font-size: 0.9em;
        }

        .stat strong {
            color: #667eea;
        }

        .coverage-bar {
            margin-top: 15px;
            background: #e0e0e0;
            height: 25px;
            border-radius: 12px;
            overflow: hidden;
            position: relative;
        }

        .coverage-fill {
            background: linear-gradient(90deg, #667eea, #764ba2);
            height: 100%;
            transition: width 1s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 600;
            font-size: 0.85em;
        }

        .controls {
            background: white;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }

        .filter-tabs {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin-bottom: 15px;
        }

        .filter-tab {
            padding: 10px 20px;
            background: #f5f5f5;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-weight: 500;
            transition: all 0.2s;
        }

        .filter-tab.active {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .filter-tab:hover {
            opacity: 0.8;
        }

        .search-box input {
            width: 100%;
            padding: 12px 20px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 1em;
            transition: border-color 0.3s;
        }

        .search-box input:focus {
            outline: none;
            border-color: #667eea;
        }

        .phoneme-sections {
            display: flex;
            flex-direction: column;
            gap: 30px;
        }

        .phoneme-section {
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }

        .phoneme-section.hidden {
            display: none;
        }

        .phoneme-header {
            display: flex;
            align-items: center;
            gap: 15px;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid #f0f0f0;
        }

        .phoneme-symbol {
            font-size: 3em;
            font-weight: 700;
            color: #667eea;
            font-family: 'Courier New', monospace;
        }

        .phoneme-info {
            flex: 1;
        }

        .phoneme-name {
            font-size: 1.3em;
            font-weight: 600;
            color: #333;
        }

        .phoneme-example {
            color: #999;
            font-size: 0.9em;
            margin-top: 3px;
        }

        .phoneme-type {
            display: inline-block;
            padding: 4px 12px;
            background: #f5f5f5;
            border-radius: 12px;
            font-size: 0.75em;
            text-transform: uppercase;
            font-weight: 600;
            color: #666;
        }

        .word-list {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 15px;
        }

        .word-item {
            border: 2px solid #f0f0f0;
            border-radius: 10px;
            padding: 15px;
            transition: all 0.2s;
        }

        .word-item:hover {
            border-color: #667eea;
            transform: translateY(-2px);
        }

        .word-text {
            font-size: 1.3em;
            font-weight: 600;
            color: #333;
            margin-bottom: 5px;
        }

        .word-ipa {
            font-family: 'Courier New', monospace;
            color: #999;
            font-size: 0.9em;
            margin-bottom: 10px;
        }

        .play-btn {
            width: 100%;
            padding: 10px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 6px;
            font-size: 0.9em;
            font-weight: 600;
            cursor: pointer;
            transition: opacity 0.2s;
        }

        .play-btn:hover {
            opacity: 0.9;
        }

        .no-results {
            text-align: center;
            padding: 60px 20px;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            display: none;
        }

        .no-results.show {
            display: block;
        }

        footer {
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: white;
            opacity: 0.9;
        }

        @media (max-width: 768px) {
            h1 {
                font-size: 1.8em;
            }

            .word-list {
                grid-template-columns: 1fr;
            }

            .filter-tabs {
                flex-direction: column;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Accent Tutor - Phonetic Sounds</h1>
            <div class="subtitle">{{ video_title }}</div>
            <a href="{{ video_url }}" target="_blank" class="video-link">Watch original video →</a>
            <div class="stats">
                <div class="stat"><strong>{{ phoneme_count }}</strong> phonemes covered</div>
                <div class="stat"><strong>{{ word_count }}</strong> word examples</div>
                <div class="stat"><strong>{{ duration }}</strong> video duration</div>
            </div>
            <div class="coverage-bar">
                <div class="coverage-fill" style="width: {{ coverage_percent }}%">
                    {{ coverage_percent }}% phoneme coverage
                </div>
            </div>
        </header>

        <div class="controls">
            <div class="filter-tabs">
                <button class="filter-tab active" data-filter="all">All Sounds</button>
                <button class="filter-tab" data-filter="vowel">Vowels</button>
                <button class="filter-tab" data-filter="diphthong">Diphthongs</button>
                <button class="filter-tab" data-filter="consonant">Consonants</button>
            </div>
            <div class="search-box">
                <input type="text" id="searchInput" placeholder="Search phonemes or words..." />
            </div>
        </div>

        <div class="phoneme-sections" id="phonemeSections">
            {% for phoneme_data in phonemes %}
            <div class="phoneme-section" data-type="{{ phoneme_data.type }}" data-phoneme="{{ phoneme_data.symbol }}">
                <div class="phoneme-header">
                    <div class="phoneme-symbol">{{ phoneme_data.symbol }}</div>
                    <div class="phoneme-info">
                        <div class="phoneme-name">{{ phoneme_data.name }}</div>
                        <div class="phoneme-example">{{ phoneme_data.example }}</div>
                    </div>
                    <span class="phoneme-type">{{ phoneme_data.type }}</span>
                </div>
                <div class="word-list">
                    {% for word in phoneme_data.words %}
                    <div class="word-item" data-word="{{ word.word }}">
                        <div class="word-text">{{ word.word }}</div>
                        <div class="word-ipa">/{{ word.ipa }}/</div>
                        <button class="play-btn" onclick="playAudio('{{ word.clip_path }}', this)">
                            ▶ Play
                        </button>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% endfor %}
        </div>

        <div class="no-results" id="noResults">
            <h2>No results found</h2>
            <p>Try a different search term or filter</p>
        </div>

        <footer>
            <p>Made with Accent Tutor • Learn phonetic sounds from real speech</p>
        </footer>
    </div>

    <script>
        // Audio playback
        let currentAudio = null;
        let currentButton = null;

        function playAudio(path, button) {
            if (currentAudio) {
                currentAudio.pause();
                currentAudio.currentTime = 0;
                if (currentButton) {
                    currentButton.textContent = '▶ Play';
                }
            }

            currentAudio = new Audio(path);
            currentButton = button;
            button.textContent = '⏸ Playing...';

            currentAudio.play();

            currentAudio.onended = function() {
                button.textContent = '▶ Play';
            };
        }

        // Filter functionality
        const filterTabs = document.querySelectorAll('.filter-tab');
        const sections = document.querySelectorAll('.phoneme-section');
        const searchInput = document.getElementById('searchInput');
        const noResults = document.getElementById('noResults');

        let currentFilter = 'all';

        filterTabs.forEach(tab => {
            tab.addEventListener('click', function() {
                filterTabs.forEach(t => t.classList.remove('active'));
                this.classList.add('active');
                currentFilter = this.dataset.filter;
                applyFilters();
            });
        });

        searchInput.addEventListener('input', function() {
            applyFilters();
        });

        function applyFilters() {
            const searchTerm = searchInput.value.toLowerCase().trim();
            let visibleCount = 0;

            sections.forEach(section => {
                const type = section.dataset.type;
                const phoneme = section.dataset.phoneme;
                const words = Array.from(section.querySelectorAll('.word-item'));

                // Type filter
                const typeMatch = currentFilter === 'all' || type === currentFilter;

                // Search filter
                let searchMatch = !searchTerm;
                if (searchTerm) {
                    searchMatch = phoneme.toLowerCase().includes(searchTerm) ||
                                  words.some(w => w.dataset.word.toLowerCase().includes(searchTerm));
                }

                if (typeMatch && searchMatch) {
                    section.classList.remove('hidden');
                    visibleCount++;
                } else {
                    section.classList.add('hidden');
                }
            });

            if (visibleCount === 0) {
                noResults.classList.add('show');
                document.getElementById('phonemeSections').style.display = 'none';
            } else {
                noResults.classList.remove('show');
                document.getElementById('phonemeSections').style.display = 'flex';
            }
        }

        // Keyboard shortcuts
        document.addEventListener('keydown', function(e) {
            if (e.key === '/' && e.target !== searchInput) {
                e.preventDefault();
                searchInput.focus();
            }
        });
    </script>
</body>
</html>
"""


def format_duration(seconds):
    """Format seconds as MM:SS"""
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes}:{secs:02d}"


def format_timestamp(seconds):
    """Format seconds as timestamp"""
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes}:{secs:02d}"


def generate_webpage(clips_data, output_dir, video_info, phoneme_mode=False, phoneme_data=None, coverage=None):
    """
    Generate HTML webpage with word clips

    Args:
        clips_data: List of dicts with word, clip_path, start, end
        output_dir: Directory to save HTML
        video_info: Video information dict
        phoneme_mode: If True, generate phoneme-organized view
        phoneme_data: Dict mapping phoneme -> list of words (for phoneme mode)
        coverage: Coverage statistics (for phoneme mode)

    Returns:
        Path to generated HTML file
    """
    if phoneme_mode and phoneme_data:
        # Generate phoneme-organized view
        phonemes_for_template = []

        # Sort phonemes by type and symbol
        phoneme_order = {'vowel': 0, 'diphthong': 1, 'consonant': 2}
        sorted_phonemes = sorted(
            phoneme_data.keys(),
            key=lambda p: (phoneme_order.get(PHONEME_CATEGORIES[p]['type'], 3), p)
        )

        for phoneme in sorted_phonemes:
            words = phoneme_data[phoneme]
            category = PHONEME_CATEGORIES[phoneme]

            phonemes_for_template.append({
                'symbol': phoneme,
                'name': category['name'],
                'example': category['example'],
                'type': category['type'],
                'words': words[:10]  # Limit to 10 examples per phoneme
            })

        template_data = {
            'video_title': video_info['title'],
            'video_url': video_info['url'],
            'phoneme_count': len(phoneme_data),
            'word_count': len(clips_data),
            'duration': format_duration(video_info['duration']),
            'coverage_percent': int(coverage['coverage_percent']) if coverage else 0,
            'phonemes': phonemes_for_template
        }

        template = Template(PHONEME_HTML_TEMPLATE)
    else:
        # Generate word-based view (original)
        clips_for_template = []
        for clip in clips_data:
            clips_for_template.append({
                'word': clip['word'],
                'clip_path': clip['clip_path'],
                'timestamp': format_timestamp(clip['start'])
            })

        template_data = {
            'video_title': video_info['title'],
            'video_url': video_info['url'],
            'word_count': len(clips_data),
            'duration': format_duration(video_info['duration']),
            'clips': clips_for_template
        }

        template = Template(HTML_TEMPLATE)

    # Render template
    html_content = template.render(**template_data)

    # Save HTML file
    html_path = Path(output_dir) / 'index.html'
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"Generated webpage: {html_path}")
    return str(html_path)
