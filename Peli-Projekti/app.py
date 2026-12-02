# Imports standard/third-party modules and defines project paths, Flask app, lock, and default leaderboard.
import json  # JSON read/write
from pathlib import Path  # File paths
from threading import Lock  # Thread safety for file writes
from flask import Flask, jsonify, request, send_from_directory  # Flask utilities

# Project folders and leaderboard storage path
BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = BASE_DIR / "data"
LEADERBOARD_FILE = DATA_DIR / "leaderboard.json"
QUESTIONS_FILE = DATA_DIR / "questions.json"
DEFAULT_QUESTIONS = []
DEFAULT_LEADERBOARD = []

# Creates a Flask app with static folder and URL path, and a lock for thread-safe JSON file access.
app = Flask(__name__, static_folder="static", static_url_path="/static")
_lock = Lock()  # Guards JSON reads/writes across threads



# Defines _read_json and _write_json to safely read JSON with fallbacks and write UTF-8 JSON to disk.
def _read_json(path: Path, default):
    if not path.exists():
        return json.loads(json.dumps(default))  # Fresh default copy
    raw = path.read_text(encoding="utf-8").strip() # Read file and strip whitespace
    
    if not raw:
        return json.loads(json.dumps(default)) # Fresh default copy for empty file
    return json.loads(raw) # Return parsed JSON

def _write_json(path: Path, payload) -> None: # Write JSON to file with UTF-8 encoding.
    DATA_DIR.mkdir(parents=True, exist_ok=True)  # Ensure data/ exists
    path.write_text( # Write JSON to leaderboard file. 
        json.dumps(payload, ensure_ascii=False, indent=2),  # Keep UTF-8 chars and non english letters readable
        encoding="utf-8",
    )

def _get_questions() -> list[dict]: # Returns the list of questions from questions.json.
    with _lock:
        data = _read_json(QUESTIONS_FILE, DEFAULT_QUESTIONS)
    return data if isinstance(data, list) else []


# Serves the frontend entry HTML, menu CSS stylesheet, and image assets from static/.
@app.get("/")
def serve_menu():
    return send_from_directory(STATIC_DIR, "index.html")  # Main game page

@app.get("/menu.css")
def serve_menu_css():
    return send_from_directory(STATIC_DIR, "menu.css")  # Menu stylesheet

@app.get("/img/<path:filename>") # Serves requested image with matching filename from static/img/ directory.
def serve_img(filename: str):
    return send_from_directory(STATIC_DIR / "img", filename)  # Serve images from static/img


@app.get("/api/question/<int:step>") # Returns the question and options for the given step as JSON to frontend.
def get_question(step: int):
    questions = _get_questions() # Get the list of questions from questions.json
    if step < 0 or step >= len(questions):
        return jsonify({"error": "Invalid question step"}), 404

    item = questions[step] # Get the question item for the given step
    return jsonify({
        "step": step,
        "total": len(questions),
        "question": item.get("question", ""),
        "options": item.get("options", []),
    }), 200 # Return question and options as JSON.


@app.post("/api/answer") # Checks the answer for the given step and returns whether it is correct along with points awarded.
def check_answer():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid JSON body"}), 400

    # Extracts step and choice from the payload, validates them, and checks if the answer is correct.
    step = payload.get("step")
    choice = str(payload.get("choice", "")).strip()
    questions = _get_questions()

    if not isinstance(step, int) or isinstance(step, bool) or step < 0 or step >= len(questions):
        return jsonify({"error": "Invalid question step"}), 400

    # Validates the choice against the available options for the question.
    expected = str(questions[step].get("correct", "")).strip()
    is_correct = choice == expected

    # Returns whether the answer is correct and the points awarded (5 for correct, 0 for incorrect).
    return jsonify({
        "correct": is_correct,
        "points": 5 if is_correct else 0,
    }), 200



@app.get("/api/leaderboard") # Returns the current leaderboard entries as JSON for frontend
def get_leaderboard():
    with _lock: # Guard JSON read with lock for thread safety
        return jsonify({"entries": _read_json(LEADERBOARD_FILE, DEFAULT_LEADERBOARD)}), 200 # Return leaderboard entries as JSON


@app.post("/api/leaderboard")
def add_leaderboard_entry(): # Adds a new leaderboard entry, validating input and updating the leaderboard file.
    payload = request.get_json(silent=True)  # Get JSON payload from request, returning None for invalid JSON

    if not isinstance(payload, dict): # Check if the payload is a dictionary
        return jsonify({"error": "Invalid JSON body"}), 400 # Return error for invalid JSON


    player = str(payload.get("player", "")).strip() # Get player name and strip whitespace
    score = payload.get("score") # Get score from payload

    if not player or len(player) > 30: # Reject empty or too long player names
        return jsonify({"error": "player must be 1 to 30 characters"}), 400 # Return error for invalid player name
    
    if not isinstance(score, int) or isinstance(score, bool) or score < 0: # Reject bools since bool is a subclass of int in Python
        return jsonify({"error": "score must be a non-negative integer"}), 400 # Return error for invalid score

    with _lock: # Guard JSON read/write with lock for thread safety
        entries = _read_json(LEADERBOARD_FILE, DEFAULT_LEADERBOARD) # Read current leaderboard entries
        entries.append({"player": player, "score": score}) # Add new entry to leaderboard
        entries.sort(key=lambda item: item["score"], reverse=True) # Sort entries by score in descending order
        top_entries = entries[:10] # Keep only the top 10 entries
        _write_json(LEADERBOARD_FILE, top_entries) # Write updated leaderboard back to file

    return jsonify({"entries": top_entries}), 201 # Return the updated leaderboard entries as JSON with 201 Created status


# Starts the local Flask development server when app.py is run directly.
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)  # Local dev server