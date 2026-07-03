import sqlite3
import os

# Menentukan lokasi folder database agar akurat
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "../database/inventory.db")

def get_db_connection():
    # Fungsi ini untuk menghubungkan aplikasi ke file database SQLite
    conn = sqlite3.connect(DATABASE_PATH)
    # Membuat format output database berbentuk dictionary (bukan tuple biasa)
    conn.row_factory = sqlite3.Row  
    return conn

def init_db():
    print("Sedang menyiapkan database Myxolidian...")
    
    # Pastikan folder database ada
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Tabel Users (Untuk akun login Admin)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )''')
    
    # 2. Tabel Master Barang
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS barang (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode TEXT UNIQUE NOT NULL,
        nama TEXT NOT NULL,
        kategori TEXT,
        harga INTEGER,
        stok INTEGER DEFAULT 0
    )''')
    
    # 3. Tabel Barang Masuk (Menyimpan riwayat masuk + sisa stok untuk LIFO)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS barang_masuk (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        barang_id INTEGER,
        tanggal TEXT,
        jumlah INTEGER,
        sisa INTEGER,
        harga INTEGER,
        FOREIGN KEY(barang_id) REFERENCES barang(id)
    )''')
    
    # 4. Tabel Barang Keluar
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS barang_keluar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        barang_id INTEGER,
        tanggal TEXT,
        jumlah INTEGER,
        FOREIGN KEY(barang_id) REFERENCES barang(id)
    )''')
    
    # 5. Tabel Detail LIFO (Menghubungkan transaksi keluar dengan batch masuk mana yang dipotong)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS detail_lifo (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        keluar_id INTEGER,
        masuk_id INTEGER,
        jumlah_diambil INTEGER,
        FOREIGN KEY(keluar_id) REFERENCES barang_keluar(id),
        FOREIGN KEY(masuk_id) REFERENCES barang_masuk(id)
    )''')
    
    # Memasukkan Akun Admin Default (Jika belum ada)
    # Username: admin | Password: admin123
    cursor.execute("INSERT OR IGNORE INTO users (id, username, password) VALUES (1, 'admin', 'admin123')")
    
    conn.commit()
    conn.close()
    print("✅ Berhasil! Database inventory.db dan 5 tabel siap digunakan.")

# Perintah ini agar script langsung berjalan jika dieksekusi di terminal
if __name__ == "__main__":
    init_db()