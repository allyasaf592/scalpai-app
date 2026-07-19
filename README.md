# ScalpAI - Streamlit App

Implementasi Streamlit untuk aplikasi identifikasi penyakit rambut & kulit kepala,
mengikuti desain 4 halaman (Beranda, Identifikasi sebelum/sesudah, Informasi Penyakit).

## 1. Cara Menjalankan

```bash
pip install -r requirements.txt
streamlit run app.py
```

Aplikasi akan terbuka otomatis di browser (biasanya `http://localhost:8501`).

## 2. Menghubungkan Model PyTorch (.pth) Anda

Aplikasi ini sudah disiapkan untuk model **ViT-B/16** (torchvision `vit_b_16`)
dengan 6 kelas output, urutan kelas:

```
0. Seborrheic Dermatitis
1. Psoriasis
2. Alopecia Areata
3. Folliculitis
4. Tinea Capitis
5. Normal / Sehat
```

Ada 2 cara memuat bobot model Anda:

**A. Taruh file di folder project (paling mudah)**
Simpan file bobot dengan nama `model.pth` (atau `vit_model.pth` /
`scalpai_model.pth`) di folder yang sama dengan `app.py`. Aplikasi akan
otomatis mendeteksi dan memuatnya saat dijalankan.

**B. Unggah lewat Sidebar**
Buka sidebar kiri ("⚙️ Pengaturan Model") lalu unggah file `.pth` Anda —
tidak perlu menaruh file secara manual.

> Jika arsitektur model Anda BUKAN `torchvision.models.vit_b_16` standar
> (misal Anda pakai `timm`, checkpoint custom, atau jumlah/urutan kelas
> berbeda), buka `app.py` lalu sesuaikan:
> - fungsi `load_model()` — ganti baris pembuatan arsitektur model
> - list `CLASSES` di bagian atas — sesuaikan urutan & nama kelas Anda

## 3. Mode Demo

Jika model belum ditemukan/berhasil dimuat, aplikasi **tidak akan error** —
ia otomatis berjalan dalam "Mode Demo" dengan hasil simulasi (deterministik
berdasarkan gambar yang diunggah) supaya seluruh alur UI tetap bisa dicoba
dan didemokan. Status ini selalu ditandai jelas di sidebar dan di halaman hasil.

## 4. Struktur Halaman

| Halaman | Deskripsi |
|---|---|
| Beranda | Hero section, statistik, tahapan sistem, tujuan sistem |
| Identifikasi | Upload gambar / ambil foto kamera + panduan pengambilan gambar |
| Identifikasi (Hasil) | Ditampilkan otomatis setelah klik "Identifikasi Penyakit": gambar, confidence score, probabilitas semua kelas, deskripsi & saran penanganan |
| Informasi Penyakit | Kartu 6 jenis kondisi dengan tombol "Lihat Detail" (modal) |

## 5. Kustomisasi Teks/Konten

Semua teks deskripsi penyakit & saran penanganan ada di dictionary
`DISEASE_INFO` di bagian atas `app.py` — mudah diedit sesuai kebutuhan Anda.
