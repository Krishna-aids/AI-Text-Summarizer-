
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from summarizer import (
    extract_pdf,
    extract_docx,
    extract_txt,
    generate_summary
)
import os

# Frontend directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
CORS(app)


# Serve frontend
@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


# Extract document text
@app.route("/extract", methods=["POST"])
def extract():
    try:
        file = request.files.get("file")

        if not file or file.filename == "":
            return jsonify({"error": "No file provided"}), 400

        ext = file.filename.rsplit(".", 1)[-1].lower()

        if ext == "pdf":
            text = extract_pdf(file)
        elif ext == "docx":
            text = extract_docx(file)
        elif ext == "txt":
            text = extract_txt(file)
        else:
            return jsonify({
                "error": "Unsupported format. Use PDF, DOCX, or TXT."
            }), 400

        if not text or not text.strip():
            return jsonify({
                "error": "Could not extract text from the document."
            }), 422

        return jsonify({"text": text})

    except Exception as e:
        app.logger.exception("Extraction Error")
        return jsonify({"error": "Failed to extract text"}), 500


# Summarize document
@app.route("/summarize", methods=["POST"])
def summarize():
    try:
        data = request.get_json(silent=True)

        if not data:
            return jsonify({"error": "No JSON body received"}), 400

        text = data.get("text")
        length = data.get("length", "medium")

        if not isinstance(text, str) or not text.strip():
            return jsonify({
                "error": "No text provided for summarization"
            }), 400

        if length not in ("short", "medium", "detailed"):
            length = "medium"

        result = generate_summary(text, length)

        return jsonify({
            "model_summary": result.get("model_summary", ""),
            "llm_summary": result.get("llm_summary", "")
        })

    except Exception:
        app.logger.exception("Summarization Error")
        return jsonify({
            "error": "Failed to generate summary"
        }), 500


# Render production server uses its PORT environment variable
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port, debug=False)
