import os
from flask import Flask, request, jsonify, send_from_directory, abort
from flask_cors import CORS
from youtube_downloader import YouTubeDownloader

app = Flask(__name__)
CORS(app)

downloader = YouTubeDownloader(download_path="./downloads")

@app.route("/")
def home():
    return send_from_directory("front", "index.html")

@app.route("/download", methods=["POST"])
def download():
    data = request.get_json(force=True)
    url = data.get("url")
    download_type = data.get("format", "video")
    quality = data.get("quality", "720p")

    if not url:
        return jsonify({"success": False, "error": "Missing YouTube URL."}), 400

    audio_only = download_type == "audio"
    resolution = quality if not audio_only else "720p"

    filename = downloader.download_video(url, resolution=resolution, audio_only=audio_only)
    if filename:
        return jsonify({"success": True, "message": "Download completed successfully.", "filename": os.path.basename(filename)})
    return jsonify({"success": False, "error": "Download failed. Check the server logs for details."}), 500

@app.route("/downloaded/<path:filename>", methods=["GET"])
def downloaded_file(filename):
    try:
        return send_from_directory(downloader.download_path, filename, as_attachment=True)
    except FileNotFoundError:
        abort(404)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
