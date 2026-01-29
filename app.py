from flask import Flask, render_template, request
from dotenv import load_dotenv
from openai import OpenAI

from quiz_ai import generate_quiz_json

load_dotenv()

app = Flask(__name__)
client = OpenAI()


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    notes = request.form.get("notes", "").strip()
    num_questions = int(request.form.get("num_questions", 5))
    difficulty = request.form.get("difficulty", "medium")

    if not notes:
        return render_template("index.html", error="Please paste some notes.")

    try:
        quiz = generate_quiz_json(client, notes, num_questions, difficulty)
        return render_template("results.html", quiz=quiz)
    except Exception as e:
        # Show a friendly message; keep the app from crashing
        return render_template(
            "index.html",
            error=f"Could not generate quiz. Details: {e}"
        )


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port)
