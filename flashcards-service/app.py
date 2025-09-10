import os, json, uuid, random
from flask import Flask, render_template, request, redirect, url_for, abort, Blueprint

# Create the Blueprint
flashcards_bp = Blueprint(
    "flashcards",
    __name__,
    url_prefix="/flashcards",
    template_folder="templates"
)

DATA_DIR = os.path.join(os.getcwd(), "data")
DATA_FILE = os.path.join(DATA_DIR, "flashcards.json")
os.makedirs(DATA_DIR, exist_ok=True)

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_data(cards):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(cards, f, indent=2)

@flashcards_bp.route("/")
def index():
    cards = load_data()
    return render_template("index.html", cards=cards)

@flashcards_bp.route("/new", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        front = request.form.get("front", "").strip()
        back = request.form.get("back", "").strip()
        if not front or not back:
            abort(400)
        cards = load_data()
        card = {"id": str(uuid.uuid4()), "front": front, "back": back}
        cards.append(card)
        save_data(cards)
        return redirect(url_for("flashcards.index"))
    return render_template("form.html")

@flashcards_bp.route("/c/<card_id>/delete", methods=["POST"])
def delete(card_id):
    cards = load_data()
    cards = [c for c in cards if c["id"] != card_id]
    save_data(cards)
    return redirect(url_for("flashcards.index"))

@flashcards_bp.route("/review")
def review():
    cards = load_data()
    card = random.choice(cards) if cards else None
    return render_template("review.html", card=card)

def create_app():
    app = Flask(__name__, template_folder="templates")
    app.register_blueprint(flashcards_bp)
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=80, debug=True)
