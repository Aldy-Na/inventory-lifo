from fastapi import APIRouter, HTTPException
from database import get_db_connection
from models import BarangMasukCreate, BarangKeluarCreate
from lifo import proses_barang_keluar_lifo
from datetime import datetime

router = APIRouter(prefix="/api", tags=["Transaksi"])

# 1. Transaksi Barang Masuk
@router.post("/barang-masuk")
def barang_masuk(data: BarangMasukCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Simpan ke tabel barang_masuk (SISA diisi sama dengan JUMLAH untuk LIFO)
        cursor.execute(
            "INSERT INTO barang_masuk (barang_id, tanggal, jumlah, sisa, harga) VALUES (?, ?, ?, ?, ?)",
            (data.barang_id, data.tanggal, data.jumlah, data.jumlah, data.harga)
        )

        # Tambahkan total stok di tabel master barang
        cursor.execute("UPDATE barang SET stok = stok + ? WHERE id = ?", (data.jumlah, data.barang_id))

        conn.commit()
        return {"status": "success", "message": "Transaksi Barang Masuk berhasil disimpan!"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

# 2. Transaksi Barang Keluar (Memanggil Logika LIFO)
@router.post("/barang-keluar")
def barang_keluar(data: BarangKeluarCreate):
    # Memanggil fungsi dari file lifo.py
    return proses_barang_keluar_lifo(data.barang_id, data.jumlah, data.tanggal)

# 3. Riwayat Transaksi (Gabungan Masuk & Keluar dengan SQL UNION)
@router.get("/riwayat")
def get_riwayat():
    conn = get_db_connection()
    cursor = conn.cursor()
    query = '''
        SELECT bm.tanggal, b.nama, 'Masuk' as jenis, bm.jumlah 
        FROM barang_masuk bm
        JOIN barang b ON bm.barang_id = b.id
        UNION ALL
        SELECT bk.tanggal, b.nama, 'Keluar' as jenis, bk.jumlah 
        FROM barang_keluar bk
        JOIN barang b ON bk.barang_id = b.id
        ORDER BY tanggal DESC
    '''
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# 4. Data Statistik untuk Dashboard
@router.get("/dashboard-stats")
def get_dashboard_stats():
    conn = get_db_connection()
    cursor = conn.cursor()

    hari_ini = datetime.now().strftime("%Y-%m-%d")

    # Hitung Total Jenis Barang
    cursor.execute("SELECT COUNT(*) as total FROM barang")
    total_barang = cursor.fetchone()['total'] or 0

    # Hitung Total Stok Seluruh Barang
    cursor.execute("SELECT SUM(stok) as total FROM barang")
    total_stok = cursor.fetchone()['total'] or 0

    # Hitung Barang Masuk Hari Ini
    cursor.execute("SELECT SUM(jumlah) as total FROM barang_masuk WHERE tanggal = ?", (hari_ini,))
    masuk_hari_ini = cursor.fetchone()['total'] or 0

    # Hitung Barang Keluar Hari Ini
    cursor.execute("SELECT SUM(jumlah) as total FROM barang_keluar WHERE tanggal = ?", (hari_ini,))
    keluar_hari_ini = cursor.fetchone()['total'] or 0

    conn.close()

    return {
        "total_barang": total_barang,
        "total_stok": total_stok,
        "masuk_hari_ini": masuk_hari_ini,
        "keluar_hari_ini": keluar_hari_ini
    }