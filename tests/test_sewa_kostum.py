"""Unit test suite untuk modul sewa kostum tari tradisional."""

from unittest.mock import patch
import pytest
import requests

from src.sewa_kostum import (
    hitung_denda_keterlambatan,
    cek_ketersediaan_gudang,
)


# 1. PENGUJIAN FUNGSI hitung_denda_keterlambatan
@pytest.mark.parametrize(
    "hari, tarif, ekspektasi",
    [
        (0, 50000, 0),  # Tepat waktu -> denda 0
        (1, 50000, 50000),  # Batas bawah terlambat 1-3 hari
        (3, 50000, 150000),  # Batas atas terlambat 1-3 hari
        (4, 50000, 225000),  # > 3 hari (4*50000 + 25000)
        (365, 10000, 3675000),  # Batas maksimum 365 hari
    ],
)
def test_hitung_denda_keterlambatan_normal(hari, tarif, ekspektasi):
    assert hitung_denda_keterlambatan(hari, tarif) == ekspektasi


@pytest.mark.parametrize(
    "hari_salah, tarif_salah",
    [
        (True, 50000),
        ("2", 50000),
        (2, False),
        (2, "50000"),
        (None, 50000),
    ],
)
def test_hitung_denda_tipe_invalid(hari_salah, tarif_salah):
    with pytest.raises(TypeError):
        hitung_denda_keterlambatan(hari_salah, tarif_salah)


@pytest.mark.parametrize(
    "hari_ekstrem, tarif_ekstrem",
    [
        (-1, 50000),  # Hari negatif
        (2, -10000),  # Tarif negatif
        (366, 50000),  # Melebihi batas maksimal 365 hari
    ],
)
def test_hitung_denda_batas_invalid(hari_ekstrem, tarif_ekstrem):
    with pytest.raises(ValueError):
        hitung_denda_keterlambatan(hari_ekstrem, tarif_ekstrem)


# 2. PENGUJIAN FUNGSI cek_ketersediaan_gudang (EXPLOITATION SAFETY & MOCKING)
@pytest.mark.parametrize("kode_bukan_str", [12345, None, ["KST-01"], True])
def test_cek_ketersediaan_tipe_invalid(kode_bukan_str):
    with pytest.raises(TypeError):
        cek_ketersediaan_gudang(kode_bukan_str)


@pytest.mark.parametrize(
    "kode_berbahaya",
    [
        "",  # Kosong
        "   ",  # Spasi saja
        "AB",  # Terlalu pendek (< 3)
        "K" * 21,  # Terlalu panjang (> 20)
        "../../admin",  # Serangan Path Traversal
        "KST_001!",  # Karakter simbol ilegal
    ],
)
def test_cek_ketersediaan_input_berbahaya(kode_berbahaya):
    with pytest.raises(ValueError):
        cek_ketersediaan_gudang(kode_berbahaya)


@patch("src.sewa_kostum.requests.get")
def test_cek_ketersediaan_tersedia_true(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"tersedia": True}

    hasil = cek_ketersediaan_gudang("KST-TARI-01")
    assert hasil is True
    mock_get.assert_called_once_with(
        "https://api.inventaris-malang.id/stok/KST-TARI-01", timeout=3
    )


@patch("src.sewa_kostum.requests.get")
def test_cek_ketersediaan_stok_kosong(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"tersedia": False}

    assert cek_ketersediaan_gudang("KST-TARI-02") is False


@patch("src.sewa_kostum.requests.get")
def test_cek_ketersediaan_http_error(mock_get):
    mock_get.return_value.status_code = 404
    assert cek_ketersediaan_gudang("KST-TARI-99") is False


@patch("src.sewa_kostum.requests.get")
def test_cek_ketersediaan_gangguan_jaringan(mock_get):
    mock_get.side_effect = requests.RequestException("Timeout koneksi")
    assert cek_ketersediaan_gudang("KST-TARI-01") is False
