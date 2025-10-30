from flask import Flask, render_template, send_from_directory
import os, zipfile, rarfile

app = Flask(__name__, static_folder='static', template_folder='templates')

MANGA_DIR = "manga"
TEMP_DIR = os.path.join("static", "temp")
os.makedirs(TEMP_DIR, exist_ok=True)

def extract_archive(file_path, target_dir):
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".cbz":
        with zipfile.ZipFile(file_path, 'r') as z:
            z.extractall(target_dir)
    elif ext == ".cbr":
        with rarfile.RarFile(file_path, 'r') as r:
            r.extractall(target_dir)
    else:
        raise ValueError("Unsupported file format")

@app.route("/")
def index():
    files = [f for f in os.listdir(MANGA_DIR) if f.endswith((".cbz", ".cbr"))]
    return render_template("index.html", files=files)

@app.route("/read/<name>")
def read(name):
    manga_path = os.path.join(MANGA_DIR, name)
    extract_dir = os.path.join(TEMP_DIR, os.path.splitext(name)[0])
    if not os.path.exists(extract_dir):
        os.makedirs(extract_dir, exist_ok=True)
        extract_archive(manga_path, extract_dir)
    pages = sorted(os.listdir(extract_dir))
    return render_template("reader.html", name=name, pages=pages)

@app.route("/page/<manga>/<page>")
def serve_page(manga, page):
    return send_from_directory(os.path.join(TEMP_DIR, manga), page)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=4060, debug=True)
