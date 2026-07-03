from database import get_db_connection
from fastapi import HTTPException

def proses_barang_keluar_lifo(barang_id: int, jumlah_diminta: int, tanggal_keluar: str):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # 1. Cek apakah barang ada dan stok master di tabel 'barang' mencukupi
        cursor.execute("SELECT stok, nama FROM barang WHERE id = ?", (barang_id,))
        barang = cursor.fetchone()
        if not barang:
            raise HTTPException(status_code=404, detail="Barang tidak ditemukan.")

        stok_sekarang = barang['stok']
        if stok_sekarang < jumlah_diminta:
            raise HTTPException(status_code=400, detail=f"Stok '{barang['nama']}' tidak mencukupi! Stok saat ini: {stok_sekarang}")

        # 2. Catat transaksi utama ke tabel barang_keluar
        cursor.execute(
            "INSERT INTO barang_keluar (barang_id, tanggal, jumlah) VALUES (?, ?, ?)",
            (barang_id, tanggal_keluar, jumlah_diminta)
        )
        keluar_id = cursor.lastrowid

        # 3. Ambil batch barang_masuk yang sisa stoknya > 0, urutkan dari yang PALING BARU (LIFO)
        # Diurutkan berdasarkan tanggal terbaru, jika tanggal sama diurutkan berdasarkan ID terbesar
        cursor.execute(
            "SELECT id, sisa FROM barang_masuk WHERE barang_id = ? AND sisa > 0 ORDER BY tanggal DESC, id DESC",
            (barang_id,)
        )
        semua_batch = cursor.fetchall()

        sisa_permintaan = jumlah_diminta

        # Loop untuk memotong stok per batch berdasarkan aturan LIFO
        for batch in semua_batch:
            if sisa_permintaan <= 0:
                break

            batch_id = batch['id']
            stok_tersedia = batch['sisa']

            if stok_tersedia >= sisa_permintaan:
                # Jika stok di batch ini cukup untuk memenuhi semua sisa permintaan
                sisa_baru_batch = stok_tersedia - sisa_permintaan
                cursor.execute("UPDATE barang_masuk SET sisa = ? WHERE id = ?", (sisa_baru_batch, batch_id))

                # Catat log detail pengambilan ke tabel detail_lifo
                cursor.execute(
                    "INSERT INTO detail_lifo (keluar_id, masuk_id, jumlah_diambil) VALUES (?, ?, ?)",
                    (keluar_id, batch_id, sisa_permintaan)
                )
                sisa_permintaan = 0
            else:
                # Jika stok di batch ini tidak cukup, habiskan stok di batch ini dan lanjut ke batch berikutnya
                cursor.execute("UPDATE barang_masuk SET sisa = 0 WHERE id = ?", (batch_id,))
                cursor.execute(
                    "INSERT INTO detail_lifo (keluar_id, masuk_id, jumlah_diambil) VALUES (?, ?, ?)",
                    (keluar_id, batch_id, stok_tersedia)
                )
                sisa_permintaan -= stok_tersedia

        # 4. Update total stok master di tabel 'barang'
        stok_akhir_master = stok_sekarang - jumlah_diminta
        cursor.execute("UPDATE barang SET stok = ? WHERE id = ?", (stok_akhir_master, barang_id))

        # Komit semua perubahan ke database jika tidak ada error
        conn.commit()
        return {"status": "success", "message": f"Berhasil mengeluarkan {jumlah_diminta} barang dengan metode LIFO."}

    except Exception as e:
        # Jika di tengah jalan ada error, batalkan semua perubahan agar data tidak korup
        conn.rollback()
        raise e
    finally:
        conn.close()