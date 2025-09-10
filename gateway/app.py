from flask import Flask, render_template, url_for

def create_app():
    app = Flask(__name__, template_folder="templates")

    @app.route("/")
    def gateway():
        # Dynamically generate URLs using url_for for safety
        services = [
            {
                "name": "Notes",
                "url": url_for("notes.index") if "notes" in app.view_functions else "/notes",
                "icon": "fa fa-book",
                "desc": "Take and manage notes"
            },
            {
                "name": "Tasks",
                "url": url_for("tasks.index") if "tasks" in app.view_functions else "/tasks",
                "icon": "fa fa-tasks",
                "desc": "Organize tasks"
            },
            {
                "name": "Flashcards",
                "url": url_for("flashcards.index") if "flashcards" in app.view_functions else "/flashcards",
                "icon": "fa fa-clone",
                "desc": "Study flashcards"
            }
        ]
        return render_template("index.html", services=services)

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=80, debug=True)
