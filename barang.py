from fastapi import APIRouter, HTTPException
from database import get_db_connection
from models import BarangCreate

router = APIRouter(prefix="/api/barang", tags=["Barang"])

# 1. Ambil Semua Data Barang
@router.get("/")
def get_all_barang():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM barang")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# 2. Tambah Barang Baru
@router.post("/")
def create_barang(data: BarangCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO barang (kode, nama, kategori, harga, stok) VALUES (?, ?, ?, ?, 0)",
            (data.kode, data.nama, data.kategori, data.harga)
        )
        conn.commit()
        return {"status": "success", "message": "Barang berhasil ditambahkan!"}
    except Exception:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Kode barang sudah digunakan!")
    finally:
        conn.close()

# 3. Edit/Update Barang
@router.put("/{barang_id}")
def update_barang(barang_id: int, data: BarangCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE barang SET kode = ?, nama = ?, kategori = ?, harga = ? WHERE id = ?",
            (data.kode, data.nama, data.kategori, data.harga, barang_id)
        )
        conn.commit()
        return {"status": "success", "message": "Barang berhasil diubah!"}
    except Exception:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Gagal mengubah barang (Kode mungkin duplikat)")
    finally:
        conn.close()

# 4. Hapus Barang
@router.delete("/{barang_id}")
def delete_barang(barang_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM barang WHERE id = ?", (barang_id,))
        conn.commit()
        return {"status": "success", "message": "Barang berhasil dihapus!"}
    except Exception:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Barang tidak bisa dihapus karena sudah ada transaksi!")
    finally:
        conn.close()