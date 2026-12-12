import os
import json
from flask import Flask, render_template, request
from google.oauth2 import service_account
from googleapiclient.discovery import build

app = Flask(__name__)

# Opsional: Isi dengan ID Folder Google Drive jika ingin menarik data langsung dari Drive
DRIVE_FOLDER_ID = os.environ.get("DRIVE_FOLDER_ID", "")
SERVICE_ACCOUNT_FILE = "credentials.json"

DATA_CONTOH = [
    {"id": "1", "name": "Pemrograman Python untuk Pemula.pdf", "webViewLink": "#"},
    {"id": "2", "name": "Pengantar Cloud Computing & Docker.pdf", "webViewLink": "#"},
    {"id": "3", "name": "Dasar-Dasar Basis Data Relasional.pdf", "webViewLink": "#"},
    {"id": "4", "name": "Algoritma dan Struktur Data.pdf", "webViewLink": "#"},
]

def ambil_daftar_buku():
    creds_json_env = os.environ.get("GOOGLE_CREDENTIALS_JSON")
    if not DRIVE_FOLDER_ID or (not os.path.exists(SERVICE_ACCOUNT_FILE) and not creds_json_env):
        return DATA_CONTOH, "Mode Demo (Data Lokal)"

    try:
        scopes = ["https://www.googleapis.com/auth/drive.readonly"]
        if creds_json_env:
            info = json.loads(creds_json_env)
            creds = service_account.Credentials.from_service_account_info(info, scopes=scopes)
        else:
            creds = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=scopes)

        service = build("drive", "v3", credentials=creds)
        query = f"'{DRIVE_FOLDER_ID}' in parents and trashed = false"
        results = service.files().list(
            q=query,
            fields="files(id, name, webViewLink)",
            pageSize=50
        ).execute()
        files = results.get("files", [])
        return files, "Terhubung ke Google Drive API"
    except Exception as e:
        return DATA_CONTOH, f"Mode Demo (Fallback: {e})"

@app.route("/")
def index():
    keyword = request.args.get("q", "").strip().lower()
    semua_buku, status_sumber = ambil_daftar_buku()

    if keyword:
        daftar_buku = [b for b in semua_buku if keyword in b["name"].lower()]
    else:
        daftar_buku = semua_buku

    return render_template(
        "index.html",
        books=daftar_buku,
        keyword=keyword,
        status_sumber=status_sumber
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=True)