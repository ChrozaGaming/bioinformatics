<div align="center">

# 🧬 Bioinformatics — `biomol3d`

### Toolkit Python untuk Visualisasi Struktur Molekul & DNA dalam 3D

*Membuat, merender, dan menjelajahi struktur biomolekul secara interaktif — langsung dari kode atau Jupyter Notebook.*

<br>

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?style=for-the-badge&logo=plotly&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)

![Status](https://img.shields.io/badge/status-active-success?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)
![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey?style=flat-square)
![PRs](https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat-square)

</div>

---

## 📖 Tentang Proyek

**`biomol3d`** adalah package Python untuk **memvisualisasikan struktur biomolekul dalam tiga dimensi** — mulai dari heliks ganda DNA, partikel virus, hingga molekul obat. Library ini dirancang agar mudah dipakai baik melalui **antarmuka command-line (CLI)** maupun langsung di dalam **Jupyter Notebook**, dengan output 3D interaktif yang dapat di-*rotate*, *pan*, dan *zoom*.

Repositori ini juga memuat sejumlah **notebook studi kasus** yang mendemonstrasikan penggunaan `biomol3d` pada topik bioinformatika nyata: pemodelan epidemiologi (COVID-19, hantavirus) dan visualisasi molekul farmasi (parasetamol).

> [!NOTE]
> Proyek ini bersifat **edukatif**. Visualisasi dan model di dalamnya ditujukan untuk pembelajaran dan eksplorasi, bukan untuk diagnosis klinis atau pengambilan keputusan medis.

---

## ✨ Fitur Utama

- 🧬 **Visualisasi DNA 3D** — render heliks ganda dengan pasangan basa, *backbone*, dan pewarnaan kustom.
- ⚛️ **Struktur molekul 3D** — bangun dan tampilkan molekul dari atom & ikatan, lengkap dengan label.
- 🎨 **Sistem styling** — tema warna, gaya garis, dan tampilan yang dapat dikonfigurasi.
- 🖥️ **Viewer interaktif** — *panning*, rotasi, dan *zoom* secara real-time.
- 🎬 **Rendering fleksibel** — output ke Matplotlib (statis/animasi) maupun 3D interaktif.
- ⌨️ **Antarmuka CLI** — jalankan visualisasi langsung dari terminal tanpa menulis kode.
- 📓 **Notebook studi kasus** — contoh penerapan pada COVID-19, hantavirus, dan parasetamol.

---

## 📦 Instalasi

### Prasyarat

- **Python 3.12** atau lebih baru
- `pip` (atau `uv` / `conda` sesuai preferensi)

### Langkah Instalasi

```bash
# 1. Clone repositori
git clone https://github.com/<username>/bioinformatics.git
cd bioinformatics

# 2. Buat & aktifkan virtual environment
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows (PowerShell)

# 3. Pasang dependensi
pip install -r requirements.txt
```

> [!TIP]
> Untuk pengguna macOS Apple Silicon (M-series), seluruh dependensi memiliki *wheel* native `arm64`, jadi instalasi berjalan tanpa kompilasi tambahan.

---

## 🚀 Penggunaan

### A. Melalui Python

```python
from biomol3d import dna, molecules, viewer

# Visualisasikan heliks ganda DNA
helix = dna.double_helix(sequence="ATGCGCTAGCTA", turns=4)
viewer.show(helix)

# Bangun dan tampilkan sebuah molekul
mol = molecules.from_atoms(...)   # definisi atom & ikatan
viewer.show(mol)
```

### B. Melalui CLI

```bash
# Tampilkan struktur DNA dari sebuah sekuens
python main.py dna --sequence ATGCGCTAGCTA --turns 4

# Render sebuah molekul
python main.py molecule --input examples/molecule.json

# Lihat semua opsi yang tersedia
python main.py --help
```

### C. Melalui Jupyter Notebook

```bash
jupyter notebook
```

Lalu buka salah satu notebook studi kasus di bawah ini, dan jalankan **`Run All`**.

> [!IMPORTANT]
> Visualisasi 3D interaktif dirender memakai **Plotly**. Untuk slider/animasi tertentu yang memakai `ipywidgets`, diperlukan **kernel Jupyter yang aktif** (bukan sekadar pratinjau notebook statis).

---

## 📓 Notebook Studi Kasus

| Notebook | Topik | Sorotan |
|---|---|---|
| **`covid19_seird_3d.ipynb`** | Pemodelan epidemiologi COVID-19 | Model SEIRD, ruang fase 3D, surface multi-parameter, perbandingan vaksin, struktur virion SARS-CoV-2 |
| **`hantavirus_simulator.ipynb`** | Simulator zoonosis hantavirus | Model Abramson–Kenkre, *carrying capacity* kritis, penyebaran spasial, animasi 3D, virion hantavirus interaktif |
| **`paracetamol.ipynb`** | Visualisasi molekul farmasi | Struktur 3D molekul parasetamol (asetaminofen) |

---

## 🗂️ Struktur Repositori

```
bioinformatics/
├── biomol3d/                   # 📦 Package inti
│   ├── __init__.py             #    Inisialisasi package & API publik
│   ├── cli.py                  #    Antarmuka command-line
│   ├── dna.py                  #    Konstruksi & visualisasi struktur DNA
│   ├── molecules.py            #    Pembangun molekul (atom, ikatan)
│   ├── render.py               #    Mesin rendering (Matplotlib / Plotly)
│   ├── styling.py              #    Tema warna, gaya garis, konfigurasi visual
│   └── viewer.py               #    Viewer 3D interaktif (pan / rotasi / zoom)
│
├── examples/                   # 📁 Berkas contoh & data input
│
├── covid19_seird_3d.ipynb      # 📓 Studi kasus: epidemiologi COVID-19
├── hantavirus_simulator.ipynb  # 📓 Studi kasus: simulator hantavirus
├── paracetamol.ipynb           # 📓 Studi kasus: molekul parasetamol
├── paracetamol.html            #    Versi HTML hasil ekspor
│
├── main.py                     # 🚪 Titik masuk utama (entry point CLI)
├── requirements.txt            # 📋 Daftar dependensi Python
├── QUICKSTART.md               # ⚡ Panduan cepat memulai
├── PARACETAMOL.md              # 📄 Catatan studi kasus parasetamol
└── README.md                   # 📖 Dokumen ini
```

---

## 🧩 Modul `biomol3d` Sekilas

| Modul | Tanggung Jawab |
|---|---|
| `dna` | Membangun representasi 3D heliks ganda dari sebuah sekuens nukleotida |
| `molecules` | Mendefinisikan molekul sebagai kumpulan atom & ikatan yang siap dirender |
| `render` | Mengubah struktur menjadi gambar/figur (Matplotlib statis atau Plotly interaktif) |
| `styling` | Menyediakan palet warna, gaya, dan preset tampilan |
| `viewer` | Menampilkan hasil render secara interaktif (rotasi, *pan*, *zoom*) |
| `cli` | Menjembatani fungsionalitas package ke terminal |

---

## 🛠️ Tech Stack

<div align="center">

| Kategori | Teknologi |
|---|---|
| **Bahasa** | Python 3.12 |
| **Komputasi numerik** | NumPy, SciPy |
| **Visualisasi statis** | Matplotlib |
| **Visualisasi interaktif** | Plotly |
| **Lingkungan interaktif** | Jupyter Notebook, ipywidgets |

</div>

---

## 🤝 Kontribusi

Kontribusi sangat diterima! Untuk berkontribusi:

1. *Fork* repositori ini.
2. Buat *branch* fitur (`git checkout -b fitur/visualisasi-baru`).
3. *Commit* perubahanmu (`git commit -m 'Menambahkan visualisasi X'`).
4. *Push* ke *branch* (`git push origin fitur/visualisasi-baru`).
5. Buka *Pull Request*.

Jika menemukan *bug* atau punya ide fitur, silakan buka [*issue*](../../issues) baru.

---

## 📄 Lisensi

Proyek ini dilisensikan di bawah **Lisensi MIT** — lihat berkas `LICENSE` untuk detail lengkap.

---

<div align="center">

**Dibuat dengan 🧬 untuk pembelajaran bioinformatika**

⭐ Beri *star* jika proyek ini bermanfaat!

</div>
