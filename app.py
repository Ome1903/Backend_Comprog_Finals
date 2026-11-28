# ---------- 1. Imports ----------
from datetime import datetime
from pathlib import Path

import pandas as pd
from flask import Flask, Response, jsonify, request

# ---------- 2. App and constants ----------
app = Flask(__name__, static_folder="static", static_url_path="")

DATA_FILE = Path("data/preferences.csv")
COLUMNS = ["Timestamp", "Participant_ID", "Gender", "Nationality",
           "Age", "Food", "Juice", "Dessert"]
CHOICES = {
    "Food":    ["Traditional food", "Western Food"],
    "Gender":  ["Female", "Male"],
    "Juice":   ["Fresh Juice", "Carbonated drinks"],
    "Dessert": ["Yes", "Maybe", "No"],
}

# ---------- 3. Data loading (Step 3) ----------
def load_data():
    if DATA_FILE.exists():
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame(columns=COLUMNS)

# ---------- 4. Cleaning functions (Step 4) ----------
def clean_nationality(value):
    text = " ".join(str(value).split())
    return text.title() if text and text.lower() != "nan" else None

def clean_age(value):
    try:
        age = int(float(value))
    except (TypeError, ValueError):
        return None
    return age if 1 <= age <= 120 else None

def clean_choice(value, field):
    lookup = {c.lower(): c for c in CHOICES[field]}
    return lookup.get(str(value).strip().lower())

# ---------- 5. Routes ----------
@app.get("/")
def index():
    return app.send_static_file("index.html")

@app.get("/api/preferences")                      # Step 3
def list_preferences():
    df = load_data()
    return Response(df.to_json(orient="records"), mimetype="application/json")

@app.post("/api/preferences")                     # Step 5
def add_preference():
    data = request.get_json(silent=True) or {}

    row = {
        "Nationality": clean_nationality(data.get("Nationality", "")),
        "Age": clean_age(data.get("Age")),
    }
    for field in CHOICES:
        row[field] = clean_choice(data.get(field), field)

    errors = [f"{k} is invalid or missing." for k, v in row.items() if v is None]
    if errors:
        return jsonify(error=" ".join(errors)), 400

    df = load_data()
    row["Timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    row["Participant_ID"] = f"P{len(df) + 1:03d}"

    df = pd.concat([df, pd.DataFrame([row])[COLUMNS]], ignore_index=True)
    DATA_FILE.parent.mkdir(exist_ok=True)
    df.to_csv(DATA_FILE, index=False)
    return jsonify(row), 201

# (Step 7's /api/stats route goes here, above the block below)

# ---------- 6. Run ----------
if __name__ == "__main__":
    app.run(debug=True)