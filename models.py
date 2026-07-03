from pydantic import BaseModel
from typing import Optional

# Model untuk validasi data Login
class LoginRequest(BaseModel):
    username: str
    password: str

# Model untuk input tambah/edit Master Barang
class BarangCreate(BaseModel):
    kode: str
    nama: str
    kategori: Optional[str] = None
    harga: int

# Model untuk transaksi Barang Masuk
class BarangMasukCreate(BaseModel):
    barang_id: int
    tanggal: str
    jumlah: int
    harga: int

# Model untuk transaksi Barang Keluar (Fitur Utama LIFO)
class BarangKeluarCreate(BaseModel):
    barang_id: int
    tanggal: str
    jumlah: int