import os, json, uuid
from flask import Flask, render_template, request, redirect, url_for, abort, Blueprint

# Create the Blueprint for Notes
notes_bp = Blueprint(
    "notes",
    __name__,
    url_prefix="/notes",
    template_folder="templates"
)

DATA_DIR = os.path.join(os.getcwd(), "data")
DATA_FILE = os.path.join(DATA_DIR, "notes.json")
os.makedirs(DATA_DIR, exist_ok=True)

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_data(notes):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2)

@notes_bp.route("/")
def index():
    notes = load_data()
    return render_template("index.html", notes=notes)

@notes_bp.route("/new", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        if not title or not content:
            abort(400)
        notes = load_data()
        note = {"id": str(uuid.uuid4()), "title": title, "content": content}
        notes.append(note)
        save_data(notes)
        return redirect(url_for("notes.index"))
    return render_template("form.html")

@notes_bp.route("/n/<note_id>")
def show(note_id):
    notes = load_data()
    note = next((n for n in notes if n["id"] == note_id), None)
    if not note:
        abort(404)
    return render_template("show.html", note=note)

@notes_bp.route("/n/<note_id>/delete", methods=["POST"])
def delete(note_id):
    notes = load_data()
    notes = [n for n in notes if n["id"] != note_id]
    save_data(notes)
    return redirect(url_for("notes.index"))

def create_app():
    app = Flask(__name__, template_folder="templates")
    app.register_blueprint(notes_bp)
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=80, debug=True)
