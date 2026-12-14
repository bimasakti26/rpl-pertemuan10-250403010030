"""Unit test suite untuk modul reservasi budaya."""

from unittest.mock import patch
import pytest
import requests

from src.reservasi_budaya import (
    validasi_pemesan,
    hitung_total_bayar,
    konfirmasi_pembayaran_gateway,
)


# 1. PENGUJIAN EXPLOITATION SAFETY & BOUNDARY ABUSE
def test_validasi_pemesan_normal():
    assert validasi_pemesan("Budi Santoso", 2) is True


@pytest.mark.parametrize(
    "nama_tidak_valid",
    [
        12345,  # Type confusion: integer
        None,  # Type confusion: None
        ["Budi"],  # Type confusion: list
    ],
)
def test_validasi_pemesan_tipe_nama_salah(nama_tidak_valid):
    with pytest.raises(TypeError):
        validasi_pemesan(nama_tidak_valid, 2)


@pytest.mark.parametrize(
    "nama_ekstrem",
    [
        "",  # String kosong
        "   ",  # Whitespace abuse
        "Ab",  # Di bawah batas minimum (< 3 karakter)
        "A" * 150,  # Payload terlalu panjang (> 80 karakter)
    ],
)
def test_validasi_pemesan_batas_nama_ditolak(nama_ekstrem):
    with pytest.raises(ValueError):
        validasi_pemesan(nama_ekstrem, 2)


@pytest.mark.parametrize("jumlah_ekstrem", [0, -1, -999, 11, 100000])
def test_validasi_pemesan_batas_tiket_ditolak(jumlah_ekstrem):
    with pytest.raises(ValueError):
        validasi_pemesan("Siti Aminah", jumlah_ekstrem)


def test_validasi_pemesan_tolak_boolean_sebagai_jumlah():
    with pytest.raises(TypeError):
        validasi_pemesan("Siti Aminah", True)


# 2. PENGUJIAN LOGIKA BISNIS DENGAN PARAMETRIZE
@pytest.mark.parametrize(
    "jumlah, kategori, ekspektasi",
    [
        (2, "PELAJAR", 50000),
        (2, "LANSIA", 70000),
        (2, "UMUM", 100000),
    ],
)
def test_hitung_total_bayar_semua_kategori(jumlah, kategori, ekspektasi):
    assert hitung_total_bayar(jumlah, kategori) == ekspektasi


def test_hitung_total_bayar_kategori_asing_ditolak():
    with pytest.raises(ValueError, match="Kategori pengunjung tidak valid"):
        hitung_total_bayar(1, "VIP_PALSU")


@pytest.mark.parametrize(
    "jumlah_salah, jenis_error",
    [
        (True, TypeError),
        ("2", TypeError),
        (0, ValueError),
        (-3, ValueError),
    ],
)
def test_hitung_total_bayar_input_invalid(jumlah_salah, jenis_error):
    with pytest.raises(jenis_error):
        hitung_total_bayar(jumlah_salah, "UMUM")


# 3. PENGUJIAN MOCKING API EKSTERNAL (TANPA INTERNET ASLI)
@patch("src.reservasi_budaya.requests.post")
def test_konfirmasi_pembayaran_sukses(mock_post):
    mock_post.return_value.status_code = 200
    hasil = konfirmasi_pembayaran_gateway("BK-MLG-001", 100000)
    assert hasil == "PEMBAYARAN_SUKSES"
    mock_post.assert_called_once()


@patch("src.reservasi_budaya.requests.post")
def test_konfirmasi_pembayaran_ditolak_gateway(mock_post):
    mock_post.return_value.status_code = 402
    hasil = konfirmasi_pembayaran_gateway("BK-MLG-002", 100000)
    assert hasil == "PEMBAYARAN_DITOLAK"


@patch("src.reservasi_budaya.requests.post")
def test_konfirmasi_pembayaran_timeout_jaringan(mock_post):
    mock_post.side_effect = requests.Timeout("Koneksi habis waktu")
    hasil = konfirmasi_pembayaran_gateway("BK-MLG-003", 100000)
    assert hasil == "GANGGUAN_JARINGAN"


@pytest.mark.parametrize(
    "id_booking, tagihan",
    [
        ("", 50000),
        ("   ", 50000),
        ("BK-001", 0),
        ("BK-001", -10000),
    ],
)
def test_konfirmasi_pembayaran_input_tidak_valid(id_booking, tagihan):
    with pytest.raises(ValueError):
        konfirmasi_pembayaran_gateway(id_booking, tagihan)
