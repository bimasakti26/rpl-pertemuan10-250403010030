"""Modul layanan reservasi tiket pertunjukan budaya Malang."""

import requests

MAX_NAMA_LEN = 80
MAX_TIKET_PER_TRANSAKSI = 10
HARGA_DASAR_TIKET = 50000


def validasi_pemesan(nama_pemesan: str, jumlah_tiket: int) -> bool:
    """Memvalidasi masukan pemesan untuk mencegah eksploitasi data."""
    # 1. Tolak tipe data tidak sesuai (termasuk bool yang merupakan turunan int)
    if not isinstance(nama_pemesan, str):
        raise TypeError("Nama pemesan harus berupa teks (str).")
    if isinstance(jumlah_tiket, bool) or not isinstance(jumlah_tiket, int):
        raise TypeError("Jumlah tiket harus berupa bilangan bulat (int).")

    # 2. Bersihkan spasi berlebih & cek batas panjang
    nama_bersih = nama_pemesan.strip()
    if not (3 <= len(nama_bersih) <= MAX_NAMA_LEN):
        raise ValueError(
            f"Panjang nama pemesan harus antara 3 hingga {MAX_NAMA_LEN} karakter."
        )

    # 3. Cek batas kuantitas pembelian
    if not (1 <= jumlah_tiket <= MAX_TIKET_PER_TRANSAKSI):
        raise ValueError(
            f"Jumlah tiket harus antara 1 hingga {MAX_TIKET_PER_TRANSAKSI}."
        )
    return True


def hitung_total_bayar(jumlah_tiket: int, kategori_pengunjung: str) -> int:
    """Menghitung total biaya tiket berdasarkan kategori pengunjung."""
    if isinstance(jumlah_tiket, bool) or not isinstance(jumlah_tiket, int):
        raise TypeError("Jumlah tiket harus berupa integer.")
    if jumlah_tiket < 1:
        raise ValueError("Jumlah tiket minimal 1.")

    subtotal = jumlah_tiket * HARGA_DASAR_TIKET
    if kategori_pengunjung == "PELAJAR":
        return int(subtotal * 0.5)  # Diskon 50%
    if kategori_pengunjung == "LANSIA":
        return int(subtotal * 0.7)  # Diskon 30%
    if kategori_pengunjung == "UMUM":
        return subtotal  # Harga normal

    raise ValueError("Kategori pengunjung tidak valid (pilih: PELAJAR, LANSIA, UMUM).")


def konfirmasi_pembayaran_gateway(id_booking: str, total_tagihan: int) -> str:
    """Mengirim permintaan verifikasi pembayaran ke API Payment Gateway eksternal."""
    if not isinstance(id_booking, str) or not id_booking.strip():
        raise ValueError("ID booking tidak boleh kosong.")
    if total_tagihan <= 0:
        raise ValueError("Total tagihan harus lebih besar dari 0.")

    url_gateway = "https://api.sandbox-gateway.id/v1/charge"
    payload = {"booking_id": id_booking.strip(), "amount": total_tagihan}

    try:
        respon = requests.post(url_gateway, json=payload, timeout=5)
        if respon.status_code == 200:
            return "PEMBAYARAN_SUKSES"
        return "PEMBAYARAN_DITOLAK"
    except requests.RequestException:
        return "GANGGUAN_JARINGAN"
