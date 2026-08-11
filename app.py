import os
import re
import glob
from pathlib import Path

import cv2
import numpy as np
import tensorflow as tf
from flask import Flask, flash, redirect, render_template, request, url_for, send_from_directory
from werkzeug.utils import secure_filename
import json
import time
import uuid
import threading

from model_utils import (
    IMG_SIZE,
    CIRCULATION_BY_DENOMINATION,
    KNOWN_DENOMINATIONS,
    get_circulation_status,
    guess_denomination_from_filename,
    prepare_image,
)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

HISTORY_FILE = "history.json"
_history_lock = threading.Lock()


def load_history():
    try:
        with _history_lock:
            if not os.path.exists(HISTORY_FILE):
                return []
            with open(HISTORY_FILE, "r", encoding="utf-8") as fh:
                return json.load(fh)
    except Exception:
        return []


def save_history(items):
    with _history_lock:
        with open(HISTORY_FILE, "w", encoding="utf-8") as fh:
            json.dump(items, fh, ensure_ascii=False, indent=2)

app = Flask(__name__)
app.secret_key = "replace-this-with-a-secure-key"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Pick a main model automatically if present
MAIN_MODEL_PATH = None
DENOM_MODEL_PATH = None

model = None
denom_model = None
model_load_error = None


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def find_models():
    global MAIN_MODEL_PATH, DENOM_MODEL_PATH
    cwd = Path.cwd()
    keras_files = list(cwd.glob("*.keras")) + list(cwd.glob("*.h5"))
    names = [p.name for p in keras_files]
    # prefer known names
    preferred_main = "currency_dual_input_model.keras"
    preferred_alt = "best_model.keras"
    preferred_denom = "currency_denomination_model.keras"

    if preferred_main in names:
        MAIN_MODEL_PATH = preferred_main
    elif preferred_alt in names:
        MAIN_MODEL_PATH = preferred_alt
    elif keras_files:
        MAIN_MODEL_PATH = keras_files[0].name

    if preferred_denom in names:
        DENOM_MODEL_PATH = preferred_denom


def load_models():
    global model, denom_model, model_load_error
    find_models()

    if not MAIN_MODEL_PATH:
        model = None
        model_load_error = "No .keras model found in project root. Place your trained model here."
        return

    try:
        model = tf.keras.models.load_model(MAIN_MODEL_PATH)
        model_load_error = None
    except Exception as exc:
        model = None
        model_load_error = f"Unable to load main model: {exc}"

    if DENOM_MODEL_PATH and os.path.exists(DENOM_MODEL_PATH):
        try:
            denom_model = tf.keras.models.load_model(DENOM_MODEL_PATH)
        except Exception:
            denom_model = None
    else:
        denom_model = None


def predict_denomination(image_path):
    if denom_model is None:
        return None

    image = cv2.imread(image_path)
    if image is None:
        return None

    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image_resized = cv2.resize(image_rgb, (IMG_SIZE, IMG_SIZE))
    image_resized = image_resized.astype("float32") / 255.0
    prediction = denom_model.predict(np.expand_dims(image_resized, axis=0), verbose=0)[0]
    index = int(np.argmax(prediction))
    if 0 <= index < len(KNOWN_DENOMINATIONS):
        return KNOWN_DENOMINATIONS[index]
    return None


@app.route("/", methods=["GET", "POST"])
def index():
    if model is None and model_load_error is None:
        load_models()

    if request.method == "POST":
        if model_load_error:
            flash(model_load_error, "error")
            return redirect(request.url)

        if "note_image" not in request.files:
            flash("Please upload an image file.", "error")
            return redirect(request.url)

        file = request.files["note_image"]
        if file.filename == "":
            flash("Please select a file to upload.", "error")
            return redirect(request.url)

        if not allowed_file(file.filename):
            flash("Allowed file types: png, jpg, jpeg", "error")
            return redirect(request.url)

        filename = secure_filename(file.filename)
        save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        # avoid overwriting
        base, ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(save_path):
            filename = f"{base}_{counter}{ext}"
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            counter += 1

        file.save(save_path)

        try:
            rgb_input, edge_input = prepare_image(save_path)
            prediction = model.predict((rgb_input, edge_input), verbose=0)[0][0]
            label = "FAKE" if prediction > 0.5 else "REAL"
            confidence = float(max(prediction, 1 - prediction) * 100.0)
            predicted_denomination = predict_denomination(save_path)
            if predicted_denomination is None:
                predicted_denomination = guess_denomination_from_filename(file.filename)
            circulation_status = get_circulation_status(predicted_denomination)

            result = {
                "label": label,
                "confidence": f"{confidence:.2f}%",
                "denomination": predicted_denomination or "Unknown",
                "circulation_status": circulation_status,
                "filename": filename,
                "image_url": url_for("uploaded_file", filename=filename),
            }

            return render_template("result.html", result=result)
        except Exception as exc:
            flash(f"Prediction error: {exc}", "error")
            return redirect(request.url)

    return render_template("index.html", model_loaded=(model is not None), model_error=model_load_error, model_name=MAIN_MODEL_PATH)



@app.route('/predict', methods=['POST'])
def predict_api():
    """API endpoint for AJAX/JS clients. Accepts a file field named 'file' or 'note_image' and
    returns JSON: { denomination, is_real, confidence, in_circulation }
    """
    if model is None and model_load_error is None:
        load_models()

    if model_load_error:
        return { 'error': model_load_error }, 500

    upload = None
    if 'file' in request.files:
        upload = request.files['file']
    elif 'note_image' in request.files:
        upload = request.files['note_image']
    else:
        return { 'error': 'No file uploaded' }, 400

    if upload.filename == '':
        return { 'error': 'Empty filename' }, 400

    if not allowed_file(upload.filename):
        return { 'error': 'Invalid file type' }, 400

    filename = secure_filename(upload.filename)
    save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    base, ext = os.path.splitext(filename)
    counter = 1
    while os.path.exists(save_path):
        filename = f"{base}_{counter}{ext}"
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        counter += 1

    upload.save(save_path)

    try:
        rgb_input, edge_input = prepare_image(save_path)
        prediction = model.predict((rgb_input, edge_input), verbose=0)[0][0]
        is_real = False if prediction > 0.5 else True
        confidence = float(max(prediction, 1 - prediction) * 100.0)
        predicted_denomination = predict_denomination(save_path)
        if predicted_denomination is None:
            predicted_denomination = guess_denomination_from_filename(upload.filename) or 'Unknown'
        in_circulation = get_circulation_status(predicted_denomination) == 'In Circulation'

        entry = {
            'id': str(uuid.uuid4()),
            'timestamp': int(time.time()),
            'filename': filename,
            'denomination': predicted_denomination,
            'is_real': bool(is_real),
            'confidence': round(confidence, 2),
            'in_circulation': bool(in_circulation),
            'image_url': url_for('uploaded_file', filename=filename)
        }

        history = load_history()
        history.insert(0, entry)
        # keep last 100 entries
        history = history[:100]
        save_history(history)

        return entry
    except Exception as exc:
        return { 'error': str(exc) }, 500



@app.route('/history', methods=['GET'])
def get_history():
    items = load_history()
    return { 'history': items }


@app.route('/history/delete', methods=['POST'])
def delete_history_item():
    try:
        data = request.get_json(force=True)
        item_id = data.get('id')
        if not item_id:
            return { 'error': 'Missing id' }, 400

        history = load_history()
        new_hist = [h for h in history if h.get('id') != item_id]
        if len(new_hist) == len(history):
            return { 'error': 'Not found' }, 404

        save_history(new_hist)
        return { 'ok': True }
    except Exception as exc:
        return { 'error': str(exc) }, 500


@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


if __name__ == "__main__":
    load_models()
    app.run(debug=True)
