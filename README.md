# Indian Currency Verification Website

This project is a Flask web application for predicting whether an uploaded Indian currency note image is real or fake. It also shows the model confidence, denomination (when available), and circulation status.

## What is included

- `app.py` — Flask web application
- `model_utils.py` — image preprocessing and helper functions
- `templates/index.html` — upload page
- `templates/result.html` — prediction result page
- `static/style.css` — page styling
- `requirements.txt` — Python dependencies

## Setup steps

1. Install Python 3.10, 3.11 or 3.12 on your laptop.
2. Open the project folder in VS Code: `c:\Users\APOORVA\Desktop\Currency`
3. Create a virtual environment and activate it:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

5. Copy your trained Kaggle model into this folder with the filename:

   The app will automatically look for a saved model in the project root. The preferred filenames are (in order):

   - `currency_dual_input_model.keras` (preferred)
   - `best_model.keras` (accepted)
   - any `*.keras` or `*.h5` file found in the project root

   If you have a separate denomination model, name it `currency_denomination_model.keras`.

6. Run the app:

   ```powershell
   python app.py
   ```

7. Open the browser at `http://127.0.0.1:5000`
8. Upload a note image and view the prediction.

## Notes

- The app predicts real/fake using your saved `currency_dual_input_model.keras`.
- If `currency_denomination_model.keras` is present, the app will also try to predict the denomination automatically.
- If denomination cannot be inferred from a second model, it will attempt to guess from the uploaded file name.
- Circulation status is shown for Indian denominations: `2000` is shown as "Not In Circulation".

The detected model filename is displayed on the upload page so you can confirm which file the app loaded.

## If the model file is missing

The app will show a helpful error message if it cannot find `currency_dual_input_model.keras` in the project root. Please place the file in the same folder as `app.py`.
