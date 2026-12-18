
import os
from flask import (
    Flask, render_template, request, redirect,
    url_for, send_from_directory, flash, abort
)
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "cloud_storage_secret")

UPLOAD_FOLDER = os.path.abspath("uploads")
MAX_FILE_SIZE = 10 * 1024 * 1024

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

ALLOWED_EXTENSIONS = {
    "pdf", "png", "jpg", "jpeg", "txt",
    "doc", "docx", "csv", "xlsx", "zip"
}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def index():
    files = sorted(os.listdir(UPLOAD_FOLDER))
    return render_template("index.html", files=files)


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        flash("No file selected!")
        return redirect(url_for("index"))

    file = request.files["file"]

    if file.filename == "":
        flash("Please select a file!")
        return redirect(url_for("index"))

    if not allowed_file(file.filename):
        flash("File type not allowed!")
        return redirect(url_for("index"))

    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)

    if os.path.exists(filepath):
        flash("File already exists!")
        return redirect(url_for("index"))

    file.save(filepath)
    flash("File uploaded successfully!")
    return redirect(url_for("index"))


@app.route("/view/<filename>")
def view_file(filename):
    safe_name = secure_filename(filename)

    if safe_name != filename:
        abort(404)

    filepath = os.path.join(UPLOAD_FOLDER, safe_name)

    if not os.path.isfile(filepath):
        abort(404)

    extension = safe_name.rsplit(".", 1)[-1].lower()

    if extension in {"doc", "docx", "xlsx", "csv", "zip"}:
        return redirect(url_for("download", filename=safe_name))

    if extension not in {"pdf", "png", "jpg", "jpeg", "txt"}:
        abort(403)

    return send_from_directory(
        UPLOAD_FOLDER,
        safe_name,
        as_attachment=False
    )


@app.route("/download/<filename>")
def download(filename):
    safe_name = secure_filename(filename)

    if safe_name != filename:
        abort(404)

    filepath = os.path.join(UPLOAD_FOLDER, safe_name)

    if not os.path.isfile(filepath):
        abort(404)

    return send_from_directory(
        UPLOAD_FOLDER,
        safe_name,
        as_attachment=True
    )


@app.route("/delete/<filename>", methods=["POST"])
def delete(filename):
    safe_name = secure_filename(filename)
    filepath = os.path.join(UPLOAD_FOLDER, safe_name)

    if safe_name == filename and os.path.isfile(filepath):
        os.remove(filepath)
        flash("File deleted successfully!")
    else:
        flash("File not found!")

    return redirect(url_for("index"))


@app.errorhandler(413)
def file_too_large(error):
    flash("File size must be below 10 MB!")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
