# Analisis Kinerja Thread, Process, dan Asyncio pada Sistem Log-Audit E-Learning Kampus
Proyek Akhir Semester mata kuliah **Arsitektur Komputer dan Sistem Operasi**
Kelompok 9, Program Studi S1 Sains Data, Universitas Negeri Surabaya (2026).

## Deskripsi Proyek

Proyek ini membangun sistem pengukuran kecil untuk membandingkan tiga model konkurensi pada Python, yaitu **threading**, **multiprocessing**, dan **asyncio**, terhadap dua job malam sebuah layanan e-learning kampus:

- **W1 (I/O-bound):** mengunduh 550 file tugas dari server HTTP lokal.
- **W2 (CPU-bound):** mengolah 231 gambar sintetis (grayscale, deteksi tepi Sobel, thresholding) dengan loop Python murni.

Setiap varian diukur dari sisi waktu total, speedup, pemakaian CPU per core, memori puncak, dan context switch, lalu hasilnya dijelaskan dengan konsep sistem operasi (GIL, penjadwalan, context switch, overhead process).

## Latar Belakang

Layanan e-learning kampus menjalankan dua job malam: W1 menghabiskan hampir seluruh waktunya menunggu respons jaringan, sedangkan W2 menghabiskan seluruh waktunya menghitung piksel. Pada Python, Global Interpreter Lock (GIL) hanya mengizinkan satu thread menjalankan bytecode pada satu waktu, sehingga model konkurensi terbaik untuk tiap job tidak dapat ditentukan dari teori saja. Tim TI ingin tahu model mana yang paling cepat untuk tiap job pada server 4 core.

## Tujuan Proyek

1. Menentukan model konkurensi tercepat untuk W1 dan W2 berdasarkan angka pengukuran.
2. Mengetahui pengaruh jumlah worker terhadap speedup, pemakaian CPU per core, memori puncak, dan context switch.
3. Membandingkan hipotesis awal kelompok dengan hasil pengukuran dan menjelaskan selisihnya dengan konsep sistem operasi.

## Fitur Program

- Empat varian eksekusi dengan tanda tangan fungsi yang sama:
  - **V1** sekuensial (baseline)
  - **V2** threading (`ThreadPoolExecutor`)
  - **V3** multiprocessing (`ProcessPoolExecutor`, metode start `spawn`, `chunksize=1`)
  - **V4** asyncio (`aiohttp` + `asyncio.Semaphore`); pada W2 diuji sebagai **V4a** (coroutine biasa) dan **V4b** (`run_in_executor` ke process pool)
- Server HTTP lokal sebagai process terpisah dengan jeda respons acak 100–150 ms.
- Variasi jumlah worker: 1, 2, 4, 8, 16, 32, 64.
- Process pemantau terpisah yang merekam CPU per core dan memori (RSS) tiap 0,2 detik.
- Pencatatan context switch (voluntary dan nonvoluntary) lewat `getrusage()`.
- Pemeriksaan kebenaran keluaran: hash SHA-256 pada W1 dan hasil V1 sebagai acuan pada W2.
- Hipotesis awal yang dikunci sebelum eksperimen (`hipotesis.json`, sidik `93da688f962b`).
- 5 ulangan per konfigurasi dengan urutan acak (total 255 pengukuran); hasil dilaporkan sebagai median dengan rentang Q1–Q3.

## Teknologi yang Digunakan

| Komponen | Keterangan |
|---|---|
| Bahasa | Python 3.14.4 (GIL aktif) |
| Konkurensi | `threading`, `multiprocessing`, `concurrent.futures`, `asyncio` |
| Jaringan | `aiohttp`, `http.server` (`ThreadingHTTPServer`) |
| Pengukuran | `psutil`, `time.perf_counter()`, `resource.getrusage()` |
| Analisis dan grafik | `pandas`, `matplotlib` |
| Lingkungan | Linux 6.18.58.1 (WSL2), x86_64, 20 core logis / 10 core fisik, RAM 8,2 GB |

## Struktur Repositori

```
.
└── project AKSO
    ├── Proyek_Arsitektur_Komputer_SO 2.ipynb    notebook utama (konfigurasi, varian, eksperimen, analisis)
    ├── grafik1_speedup.png                      grafik speedup per varian (W1 dan W2)
    ├── grafik2_cpu_per_core.png                 grafik CPU per core, W2 dengan 4 worker (V2 vs V3)
    ├── grafik3_context_switch.png               grafik context switch voluntary dan nonvoluntary
    ├── hasil_mentah.csv                         seluruh pengukuran mentah (255 baris)
    ├── hipotesis.json                           hipotesis terkunci beserta waktu dan sidik
    ├── konfig_kelompok.json                     identitas dan konfigurasi kelompok
    ├── pemantau_lokal.py                        process pemantau CPU per core dan memori (dibuat notebook, Bagian 6)
    ├── referensi_cd1d9f86.json                  keluaran V1 sebagai acuan kebenaran
    ├── server_lokal.py                          server HTTP lokal untuk W1 (dibuat notebook, Bagian 4)
    └── tugas.py                                 fungsi tugas W1 dan W2 (dibuat notebook, Bagian 3)

```

## Persyaratan Instalasi

- **Linux atau WSL2.** Notebook memakai modul `resource` yang hanya tersedia di Linux.
- Python 3.14 (atau versi yang dipakai kelompok; hasil laporan diukur pada 3.14.4).
- Jupyter Notebook atau JupyterLab.
- Pustaka pihak ketiga:

```bash
pip install aiohttp psutil pandas matplotlib jupyter
```

## Cara Menjalankan Program

1. Clone repositori dan masuk ke foldernya:

   ```bash
   git clone [(https://github.com/pinkiesroses/UAS-AKSO-KELOMPOK-9)]
   cd [/home/naila_syahrina/proyek/]
   ```

2. (Opsional) Buat virtual environment dan pasang pustaka:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install aiohttp psutil pandas matplotlib jupyter
   ```

3. Jalankan Jupyter dari dalam Linux/WSL2:

   ```bash
   cd "Project AKSO"
   jupyter notebook
   ```

4. Buka `Proyek_Arsitektur_Komputer_SO 2.ipynb`, pastikan `mode_uji_cepat = False` pada `KONFIG`, lalu jalankan semua sel dari atas ke bawah. Server HTTP lokal dan process pemantau dijalankan otomatis oleh notebook.
5. Hasil mentah ditulis ke `hasil_mentah.csv`, dan grafik serta tabel ringkasan dibuat pada sel analisis.

Catatan: seluruh eksperimen memakai 5 ulangan dan 255 pengukuran, sehingga proses lengkap memerlukan waktu cukup lama. Untuk uji singkat, ubah `mode_uji_cepat = True` (hasilnya tidak dipakai untuk laporan). Jalankan tanpa aplikasi berat lain agar pengukuran tidak terganggu.

Konfigurasi yang dipakai kelompok (ID konfigurasi `cd1d9f86`):

| Parameter | Nilai |
|---|---|
| seed | 9055 |
| n_file (W1) | 550 |
| delay_ms | 100–150 |
| ukuran_kb | 50–150 |
| n_gambar (W2) | 231 |
| sisi_gambar | 100 px |
| ambang | 101 |
| worker | 1, 2, 4, 8, 16, 32, 64 |
| ulangan | 5 |
| metode_start | spawn |

## Dokumentasi Program

Laporan lengkap (lingkungan, implementasi, metodologi, hipotesis, hasil, dan jawaban enam pertanyaan analisis) ada pada `laporan/[NAMA_LAPORAN].pdf`.

Ringkasan hasil (median, 5 ulangan):

| Workload | Model terbaik | Bukti |
|---|---|---|
| W1 (I/O-bound) | V2 threading atau V4 asyncio | 4,00× dan 3,99× pada 4 worker; 59,19× dan 59,24× pada 64 worker. V4 lebih hemat context switch (362 berbanding 2.463 pada 64 worker). V3 tertinggal (37,12×) dengan memori 1.948 MB |
| W2 (CPU-bound) | V3 multiprocessing atau V4b (`run_in_executor`) | 3,25× dan 3,28× pada 4 worker; puncak 4,30× dan 4,76× pada 8 worker. V2 dan V4a tidak mempercepat (sekitar 0,95× sampai 1,0×) |

Keterbatasan utama: mesin ukur memiliki 20 core logis (bukan 4 core seperti studi kasus), berjalan di WSL2, server lokal berbagi CPU dengan program yang diukur, dan hanya 5 ulangan per konfigurasi.

## Identitas Pengembang

**Kelompok 9**, Program Studi S1 Sains Data, Fakultas Matematika dan Ilmu Pengetahuan Alam, Universitas Negeri Surabaya, 2026.

| No | Nama | NIM |
|---|---|---|
| 1 | Annisa Kayla Yasmin | 26031554027 |
| 2 | Naila Syahrina | 26031554016 |
| 3 | M. Vicky Ardiansyah | 26031554168 |
