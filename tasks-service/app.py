import os, json, uuid
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, abort, Blueprint

# Create the Blueprint for Tasks
tasks_bp = Blueprint(
    "tasks",
    __name__,
    url_prefix="/tasks",
    template_folder="templates"
)

DATA_DIR = os.path.join(os.getcwd(), "data")
DATA_FILE = os.path.join(DATA_DIR, "tasks.json")
os.makedirs(DATA_DIR, exist_ok=True)

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_data(tasks):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)

@tasks_bp.route("/")
def index():
    tasks = load_data()
    # Sort: incomplete first, then by due date
    tasks.sort(key=lambda t: (t.get("done", False), t.get("due_date") or "9999-12-31"))
    return render_template("index.html", tasks=tasks)

@tasks_bp.route("/new", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        due_date = request.form.get("due_date", "").strip()
        priority = request.form.get("priority", "Medium")
        if not title:
            abort(400)
        tasks = load_data()
        task = {
            "id": str(uuid.uuid4()),
            "title": title,
            "due_date": due_date if due_date else None,
            "priority": priority,
            "done": False
        }
        tasks.append(task)
        save_data(tasks)
        return redirect(url_for("tasks.index"))
    return render_template("form.html")

@tasks_bp.route("/t/<task_id>/toggle", methods=["POST"])
def toggle(task_id):
    tasks = load_data()
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = not t["done"]
            save_data(tasks)
            return redirect(url_for("tasks.index"))
    abort(404)

@tasks_bp.route("/t/<task_id>/delete", methods=["POST"])
def delete(task_id):
    tasks = load_data()
    tasks = [t for t in tasks if t["id"] != task_id]
    save_data(tasks)
    return redirect(url_for("tasks.index"))

def create_app():
    app = Flask(__name__, template_folder="templates")
    app.register_blueprint(tasks_bp)
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=80, debug=True)
