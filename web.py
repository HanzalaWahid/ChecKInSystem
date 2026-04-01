import os
from datetime import datetime
from flask import Flask, send_from_directory, render_template_string

app = Flask(__name__)
PHOTOS_DIR = '/app/photos'
os.makedirs(PHOTOS_DIR, exist_ok=True)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Attendance Photos</title>
    <style>
        :root {
            --bg-color: #121212;
            --text-color: #ffffff;
            --card-bg: #1e1e1e;
            --accent-color: #0096ff;
            --hover-color: #007acc;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-color);
            margin: 0;
            padding: 20px;
        }
        h1 {
            text-align: center;
            color: var(--accent-color);
            margin-bottom: 40px;
        }
        .gallery {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 20px;
            max-width: 1400px;
            margin: 0 auto;
        }
        .card {
            background-color: var(--card-bg);
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
            transition: transform 0.2s, box-shadow 0.2s;
            display: flex;
            flex-direction: column;
        }
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 15px rgba(0,0,0,0.5);
        }
        .image-container {
            width: 100%;
            height: 200px;
            overflow: hidden;
            background-color: #000;
        }
        .card img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
        .card-content {
            padding: 15px;
            flex-grow: 1;
            display: flex;
            flex-direction: column;
        }
        .uid {
            font-size: 1.2rem;
            font-weight: bold;
            margin: 0 0 5px 0;
            color: var(--accent-color);
        }
        .timestamp {
            font-size: 0.9rem;
            color: #aaa;
            margin: 0 0 15px 0;
        }
        .download-btn {
            display: block;
            text-align: center;
            background-color: var(--accent-color);
            color: white;
            text-decoration: none;
            padding: 10px;
            border-radius: 6px;
            font-weight: bold;
            margin-top: auto;
            transition: background-color 0.2s;
        }
        .download-btn:hover {
            background-color: var(--hover-color);
        }
        .empty-state {
            text-align: center;
            font-size: 1.2rem;
            color: #888;
            grid-column: 1 / -1;
            padding: 50px;
        }
    </style>
</head>
<body>
    <h1>Attendance Photos Dashboard</h1>
    <div class="gallery">
        {% if not photos %}
            <div class="empty-state">No photos captured yet. Waiting for scans...</div>
        {% else %}
            {% for photo in photos %}
            <div class="card">
                <div class="image-container">
                    <img src="/photo/{{ photo.filename }}" alt="Attendance {{ photo.uid }}" loading="lazy">
                </div>
                <div class="card-content">
                    <p class="uid">UID: {{ photo.uid }}</p>
                    <p class="timestamp">{{ photo.time_str }}</p>
                    <a href="/download/{{ photo.filename }}" class="download-btn" download>Download Photo</a>
                </div>
            </div>
            {% endfor %}
        {% endif %}
    </div>
</body>
</html>
"""

def parse_filename(filename):
    # Expected format: attendance_<UID>_<YYYYMMDD>_<HHMMSS>.jpg
    parts = filename.replace('.jpg', '').split('_')
    if len(parts) >= 4:
        uid = parts[1]
        date_str = parts[2]
        time_str = parts[3]
        try:
            dt = datetime.strptime(f"{date_str}_{time_str}", "%Y%m%d_%H%M%S")
            formatted_time = dt.strftime("%B %d, %Y - %I:%M:%S %p")
        except ValueError:
            formatted_time = f"{date_str} {time_str}"
        return uid, formatted_time
    
    return "Unknown", filename

@app.route('/')
def gallery():
    try:
        files = [f for f in os.listdir(PHOTOS_DIR) if f.endswith('.jpg')]
    except FileNotFoundError:
        files = []
        
    # Sort files physically by modified time (newest first)
    files.sort(key=lambda x: os.path.getmtime(os.path.join(PHOTOS_DIR, x)), reverse=True)
    
    photos = []
    for f in files:
        uid, time_str = parse_filename(f)
        photos.append({
            'filename': f,
            'uid': uid,
            'time_str': time_str
        })
        
    return render_template_string(HTML_TEMPLATE, photos=photos)

@app.route('/photo/<filename>')
def serve_photo(filename):
    return send_from_directory(PHOTOS_DIR, filename)

@app.route('/download/<filename>')
def download_photo(filename):
    return send_from_directory(PHOTOS_DIR, filename, as_attachment=True)

if __name__ == '__main__':
    print("Starting photo viewer web server on port 8080...")
    app.run(host='0.0.0.0', port=8080)
