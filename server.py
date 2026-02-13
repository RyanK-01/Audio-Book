import os
import threading
import asyncio

from flask import Flask, request, jsonify
from flask_cors import CORS
from text_processor.file_loader import detect_file_type
from text_processor.processor import PodcastEngine

app = Flask(__name__)
CORS(app)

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

    output_path = os.path.join(BASE_DIR, 'text_processor', 'outputs')
    if not os.path.exists(output_path):
        os.makedirs(output_path)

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

    extracted_text = "\n".join([item['text'] for item in file_data])
    print(f"[PIPELINE] Text extraction complete. \n{len(extracted_text)} chars", flush=True)

    # use the podcast engine
    engine = PodcastEngine()
    chunks = engine.get_chunks(extracted_text)
    # script = engine.generate_script(chunks)

    # name of the output file
    filename = os.path.basename(filepath)
    output_path = app.config['OUTPUT_FOLDER']
    filename = ".".join(filename.split('.')[:-1])

    audio_path = os.path.join(output_path, f'{filename}.mp3')
    script_path = os.path.join(output_path, f'{filename}_script.txt')

    # temporary to not exahust api
    script = ''
    with open(script_path, 'r') as file:
        script = file.read()

    print("[SCRIPT] read script", flush=True)

    # save the script to the output path
    # f = open(script_path, "w", encoding="utf-8")
    # f.write(script)
    # f.close()
    # print(f"[1][SCRIPT] Script saved to: {script_path}", flush=True)

    # save the audio to output path
    asyncio.run(engine.create_audio(script, output_path=output_path))

    print("OUTPUT DONE")


if __name__ == '__main__':

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'text_processor', 'content')
    OUTPUT_FOLDER = os.path.join(BASE_DIR, 'text_processor', 'outputs')

    # ensure the folders are existing

    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)

    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)

    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
    app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

    app.run(debug=True, port=5001)
