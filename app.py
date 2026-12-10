# Imports standard/third-party modules and defines project paths
import json  # JSON read/write
from pathlib import Path  # File paths
from flask import Flask, jsonify, request, send_from_directory  # Flask utilities


# Defines project directories and file paths for static assets, data, leaderboard, and questions.
BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = BASE_DIR / "data"
LEADERBOARD_FILE = DATA_DIR / "leaderboard.json"
QUESTIONS_FILE = DATA_DIR / "questions.json"


# Default values for questions and leaderboard if files are missing or empty
DEFAULT_QUESTIONS = []
DEFAULT_LEADERBOARD = []


# Creates a Flask app with static folder and URL path, and a lock for thread-safe JSON file access.
app = Flask(__name__, static_folder="static", static_url_path="/static")



#############################################################################################
# Functions for reading and writing JSON files + getting questions list from questions.json #
#############################################################################################

# Defines _read_json to read JSON from a given path, returning a default value if the file doesn't exist or is empty.
def _read_json(path: Path, default):

    # Returns the parsed JSON from the given path, or a fresh copy of default if the file doesn't exist or is empty.
    if not path.exists():
        return json.loads(json.dumps(default))
    
    raw = path.read_text(encoding="utf-8").strip()

    # Return default if file is empty, otherwise parse JSON
    if not raw:
        return json.loads(json.dumps(default))
    
    return json.loads(raw) # Return parsed JSON if file exists and is not empty


# Writes JSON to the given path with UTF-8 encoding, ensuring the data directory exists.
def _write_json(path: Path, payload) -> None:

    DATA_DIR.mkdir(parents=True, exist_ok=True)  # Ensure data/ exists

    # Write the JSON payload to the file with UTF-8 encoding, keeping non-English characters readable.
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8",
    )


def _get_questions() -> list[dict]: # Returns the list of questions from questions.json.
    data = _read_json(QUESTIONS_FILE, DEFAULT_QUESTIONS)
    return data if isinstance(data, list) else []




#############################################################################################
# Flask routes for serving frontend html, CSS and filename matching background images       #
#############################################################################################

# Serves the frontend index HTML
@app.get("/")
def serve_menu():
    return send_from_directory(STATIC_DIR, "index.html")

# Serves the menu CSS file
@app.get("/menu.css")
def serve_menu_css():
    return send_from_directory(STATIC_DIR, "menu.css")

# Serves requested background image from static/img/ with matching filename
@app.get("/img/<path:filename>") 
def serve_img(filename: str):
    return send_from_directory(STATIC_DIR / "img", filename)


#############################################################################################
# Logic for handeling question and answer requests form fronted.                            #
#############################################################################################

# JavaScript asks for question and options for their current step number.
@app.get("/api/question/<int:step>")
def get_question(step: int):

    # Check if valid step number
    questions = _get_questions()
    if step < 0 or step >= len(questions):
        return jsonify({"error": "Invalid question step"}), 404

    # If valid step, returns a JSON object holding...
    item = questions[step]
    return jsonify({
        "step": step, # current step number
        "total": len(questions), # total number of questions
        "question": item.get("question", ""), # steps question text
        "options": item.get("options", []), # options for question
    }), 200


# JavaScript sends step number and what the player picked as an answer. 
# Backend checks if the answer is correct and returns a JSON object with correct answer and 5 or 0 points. 
@app.post("/api/answer")

def check_answer():
    payload = request.get_json(silent=True)

    # Check if payload is a dictionary
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid JSON body"}), 400

    # create variables for step and choice_index from the payload
    step = payload.get("step")
    choice_index = payload.get("choice_index")
    questions = _get_questions() # Get the list of questions from questions.json

    # Check if step is an integer and within the valid range of questions
    if isinstance(step, bool) or not isinstance(step, int) or not (0 <= step < len(questions)):
        return jsonify({"error": "Invalid question step"}), 400

    # Check if choice_index is an integer
    if isinstance(choice_index, bool) or not isinstance(choice_index, int):
        return jsonify({"error": "choice_index must be an integer"}), 400

    expected_index = questions[step].get("correct") # Get the correct answer for the question of the current step.

    # Check if expected_index is an integer and matches the choice_index
    is_correct = (
        not isinstance(expected_index, bool)
        and isinstance(expected_index, int)
        and choice_index == expected_index
    )

    # Return whether the answer is correct and the points awarded (5 for correct, 0 for incorrect)
    return jsonify({
        "correct": is_correct,
        "points": 5 if is_correct else 0,
    }), 200



#############################################################################################
# Gives the frontend current leaderboard entries and adds new scores + sorting and checking #
#############################################################################################


@app.get("/api/leaderboard") # Returns the current leaderboard entries as JSON for frontend
def get_leaderboard():
        return jsonify({"entries": _read_json(LEADERBOARD_FILE, DEFAULT_LEADERBOARD)}), 200 


@app.post("/api/leaderboard")

# When game ends, script sends playes name and score. 
# Backend checks if name and score are valid, adds the entry to leaderboare
# Sorts leaderboard, keeps only top 10 and returns the updated leaderboard as JSON.
def add_leaderboard_entry():
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict): # Check if the payload is a dictionary
        return jsonify({"error": "Invalid JSON body"}), 400


    player = str(payload.get("player", "")).strip() # Get player name and strip whitespace
    score = payload.get("score") # Get score from payload

    if not player or len(player) > 30: # Reject empty or too long player names
        return jsonify({"error": "player must be 1 to 30 characters"}), 400
    
    if not isinstance(score, int) or isinstance(score, bool) or score < 0: # Reject invalid score types. 
        return jsonify({"error": "score must be a non-negative integer"}), 400


    entries = _read_json(LEADERBOARD_FILE, DEFAULT_LEADERBOARD) # Read current leaderboard entries
    entries.append({"player": player, "score": score}) # Add new entry to leaderboard
    entries.sort(key=lambda item: item["score"], reverse=True) # Sort entries by score in descending order
    top_entries = entries[:10] # Keep only top 10 entries
    _write_json(LEADERBOARD_FILE, top_entries) # Write updated leaderboard back to file

    return jsonify({"entries": top_entries}), 201 # Return the updated leaderboard entries as JSON with 201 Created status



if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)