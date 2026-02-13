import os
import threading

from flask import Flask, request, jsonify
from flask_cors import CORS
from text_processor.file_loader import detect_file_type

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 2. Join it with your desired folder
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'text_processor', 'content')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({
            'error': 'No file part'
        }), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({
            'error': 'No selected file'
        }), 400

    if file:
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        thread = threading.Thread(target=run_podcast_pipeline, args=(filepath,))
        thread.start()

        return jsonify({
            'message': 'File uploaded successfully. Processing started in background.',
            'filename': filename
        }), 200

# get the script of the uploaded content
def run_podcast_pipeline(filepath):

    # check if the content/ directory is empty
    if len(os.listdir(UPLOAD_FOLDER)) == 0:
        return jsonify({
            'error': f'{UPLOAD_FOLDER} is empty'
        }), 400

    print(f"[PIPELINE] Processing started for: {filepath}", flush=True)

    file_data = detect_file_type(filepath)

    if not file_data:
        print(f"[ERROR] No text could be extracted from {filepath}", flush=True)
        return

    full_text = "\n".join([item['text'] for item in file_data])
    print(f"[PIPELINE] Text extraction complete. Length: {len(full_text)} chars", flush=True)


if __name__ == '__main__':
    app.run(debug=True, port=5001)
