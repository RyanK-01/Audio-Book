import os
import asyncio
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from text_processor.file_loader import detect_file_type
from text_processor.processor import PodcastEngine

app = Flask(__name__)
CORS(app)

# Setup Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'text_processor', 'content')
OUTPUT_FOLDER = os.path.join(BASE_DIR, 'text_processor', 'outputs')

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    # Process the pipeline
    run_podcast_pipeline(filepath)

    # We return a static name 'audio.mp3' as defined in processor.py
    return jsonify({
        'message': 'Processing complete',
        'audio_url': 'http://localhost:5001/download/audio.mp3'
    }), 200

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(app.config['OUTPUT_FOLDER'], filename)

def run_podcast_pipeline(filepath):
    print(f"[PIPELINE] Processing: {filepath}", flush=True)

    file_data = detect_file_type(filepath)
    if not file_data: return

    # Determine script path based on input filename
    filename_base = os.path.splitext(os.path.basename(filepath))[0]
    script_path = os.path.join(app.config['OUTPUT_FOLDER'], f'{filename_base}_script.txt')

    # Retrieval logic (using existing script to save tokens)
    if os.path.exists(script_path):
        with open(script_path, 'r', encoding='utf-8') as f:
            script = f.read()
    else:
        print(f"[ERROR] Script missing at {script_path}. Generate one first!", flush=True)
        return

    # Audio generation
    engine = PodcastEngine()
    asyncio.run(engine.create_audio(script, output_path=app.config['OUTPUT_FOLDER']))

if __name__ == '__main__':
    for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
        os.makedirs(folder, exist_ok=True)
    app.run(debug=True, port=5001)