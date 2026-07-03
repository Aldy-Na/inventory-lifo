from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pathlib import Path
import os

# Import router API yang sudah kita buat sebelumnya
import auth
import barang
import transaksi

app = FastAPI(title="Myxolidian Inventory LIFO")

# Hubungkan router API ke aplikasi utama
app.include_router(auth.router)
app.include_router(barang.router)
app.include_router(transaksi.router)

# Cek dan mount folder assets agar file CSS/JS Bootstrap terbaca
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "../assets")
FRONTEND_DIR = os.path.join(BASE_DIR, "../frontend")

if os.path.exists(ASSETS_DIR):
    app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="assets")

# --- ROUTE UNTUK MENAMPILKAN HALAMAN WEB (FRONTEND) ---
def render_html(filename: str):
    file_path = os.path.join(FRONTEND_DIR, filename)
    if os.path.exists(file_path):
        return HTMLResponse(content=Path(file_path).read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>Halaman tidak ditemukan</h1>", status_code=404)

@app.get("/")
def halaman_login():
    return render_html("login.html")

@app.get("/dashboard")
def halaman_dashboard():
    return render_html("dashboard.html")

@app.get("/barang")
def halaman_barang():
    return render_html("barang.html")

@app.get("/masuk")
def halaman_masuk():
    return render_html("masuk.html")

@app.get("/keluar")
def halaman_keluar():
    return render_html("keluar.html")

@app.get("/transaksi")
def halaman_riwayat():
    return render_html("transaksi.html")