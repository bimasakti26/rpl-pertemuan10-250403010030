"""Modul layanan penyewaan kostum tari tradisional Malang."""

import requests

PENALTI_TERLAMBAT = 25000
MAX_HARI_TERLAMBAT = 365


def hitung_denda_keterlambatan(hari_terlambat: int, tarif_harian: int) -> int:
    """Menghitung denda keterlambatan pengembalian kostum."""
    # 1. Validasi tipe data (tolak bool dan non-int)
    if isinstance(hari_terlambat, bool) or not isinstance(hari_terlambat, int):
        raise TypeError("Hari terlambat harus berupa integer.")
    if isinstance(tarif_harian, bool) or not isinstance(tarif_harian, int):
        raise TypeError("Tarif harian harus berupa integer.")

    # 2. Validasi batas nilai (Boundary Limits)
    if hari_terlambat < 0 or tarif_harian < 0:
        raise ValueError("Hari terlambat dan tarif harian tidak boleh negatif.")
    if hari_terlambat > MAX_HARI_TERLAMBAT:
        raise ValueError(
            f"Hari terlambat tidak boleh melebihi {MAX_HARI_TERLAMBAT} hari."
        )

    # 3. Aturan bisnis perhitungan denda
    if hari_terlambat == 0:
        return 0
    if hari_terlambat <= 3:
        return hari_terlambat * tarif_harian
    return (hari_terlambat * tarif_harian) + PENALTI_TERLAMBAT


def cek_ketersediaan_gudang(kode_kostum: str) -> bool:
    """Memeriksa ketersediaan stok kostum di API gudang eksternal."""
    # 1. Validasi tipe data dan string kosong
    if not isinstance(kode_kostum, str):
        raise TypeError("Kode kostum harus berupa teks (str).")

    kode_bersih = kode_kostum.strip()
    if not (3 <= len(kode_bersih) <= 20):
        raise ValueError("Panjang kode kostum harus antara 3 hingga 20 karakter.")

    # 2. Cegah Path Traversal (hanya izinkan huruf, angka, dan tanda hubung)
    if not kode_bersih.replace("-", "").isalnum():
        raise ValueError(
            "Kode kostum hanya boleh berisi huruf, angka, atau tanda hubung (-)."
        )

    # 3. Panggil API eksternal dengan penanganan error
    url = f"https://api.inventaris-malang.id/stok/{kode_bersih}"
    try:
        respon = requests.get(url, timeout=3)
        if respon.status_code == 200 and respon.json().get("tersedia") is True:
            return True
        return False
    except requests.RequestException:
        return False
