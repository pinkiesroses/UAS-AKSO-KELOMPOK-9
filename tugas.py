"""Modul tugas proyek SO. Fungsi di file ini di-import oleh process worker."""
import hashlib
import random
import urllib.request


# ================= W1: unduh satu file =================
def unduh(i, port):
    """Unduh file ke-i dari server lokal, kembalikan hash SHA-256 isinya."""
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/file/{i}", timeout=60) as resp:
        data = resp.read()
    return hashlib.sha256(data).hexdigest()


# ================= W2: olah satu gambar =================
def buat_gambar(i, seed, sisi):
    """ Gambar RGB sintetis yang deterministik: list baris berisi tuple (r, g, b)."""
    rng = random.Random(seed * 100_003 + i)
    cx, cy = rng.randrange(sisi), rng.randrange(sisi)
    skala = 255 / sisi
    gambar = []
    for y in range(sisi):
        baris = []
        for x in range(sisi):
            v = max(0, 255 - int((abs(x - cx) + abs(y - cy)) * skala))
            baris.append(((v + rng.randrange(48)) % 256,
                          (v // 2 + rng.randrange(48)) % 256,
                          (255 - v + rng.randrange(48)) % 256))
        gambar.append(baris)
    return gambar


def grayscale(gambar):
    """Luminance: 0.299 R + 0.587 G + 0.114 B"""
    return [[(299 * r + 587 * g + 114 * b) // 1000 for (r, g, b) in baris]
            for baris in gambar]


def operasi_tambahan(gray):
    """Deteksi tepi Sobel. Tepi gambar: clamp ke piksel terdekat."""
    n = len(gray)
    hasil = []
    for y in range(n):
        atas = gray[max(y - 1, 0)]
        tengah = gray[y]
        bawah = gray[min(y + 1, n - 1)]
        baris = []
        for x in range(n):
            xa = max(x - 1, 0)
            xb = min(x + 1, n - 1)
            gx = (atas[xb] + 2 * tengah[xb] + bawah[xb]) - (atas[xa] + 2 * tengah[xa] + bawah[xa])
            gy = (bawah[xa] + 2 * bawah[x] + bawah[xb]) - (atas[xa] + 2 * atas[x] + atas[xb])
            m = int((gx * gx + gy * gy) ** 0.5)
            baris.append(min(m, 255))
        hasil.append(baris)
    return hasil


def threshold(gray, ambang):
    """Piksel >= ambang menjadi 255, selain itu 0."""
    return [[255 if v >= ambang else 0 for v in baris] for baris in gray]


def olah_gambar(i, seed, sisi, ambang):
    """[DISEDIAKAN] Pipeline lengkap W2. Mengembalikan hash hasil agar keluaran antarvarian bisa dibandingkan."""
    g = grayscale(buat_gambar(i, seed, sisi))
    g = operasi_tambahan(g)
    biner = threshold(g, ambang)
    return hashlib.sha256(bytes(v for baris in biner for v in baris)).hexdigest()
