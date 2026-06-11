<div align="center">

# 🦠 COVID-19 SEIRD 3D — Studi Kasus Epidemiologi

### Pemodelan Dinamika Penularan, Simulasi Stokastik, Visualisasi 3D & Perbandingan Vaksin

*Replikasi pedagogis penyebaran COVID-19 menggunakan model kompartemen SEIRD, lengkap dengan struktur molekuler 3D interaktif.*

<br>

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)

![Model](https://img.shields.io/badge/model-SEIRD-blue?style=flat-square)
![Notebook](https://img.shields.io/badge/notebook-51%20sel-success?style=flat-square)
![Status](https://img.shields.io/badge/status-selesai-brightgreen?style=flat-square)

📄 **Berkas:** `covid19_seird_3d.ipynb`

</div>

---

## 📖 Tentang Notebook

Notebook ini mereplikasi dinamika penyebaran **COVID-19** menggunakan **model kompartemen SEIRD** (Susceptible–Exposed–Infectious–Recovered–Deceased) yang diperluas. Selain pemodelan epidemiologi klasik, notebook ini dilengkapi **visualisasi 3D ruang fase**, **simulasi stokastik**, **analisis skenario intervensi**, **perbandingan lima vaksin**, hingga **struktur molekuler 3D interaktif** virus SARS-CoV-2 dan heliks asam nukleat.

> [!NOTE]
> Studi ini bersifat **edukatif/replikasi**. Nilai parameter mengacu pada rentang literatur awal pandemi (2020–2021) yang disederhanakan untuk demonstrasi. **Bukan** alat prediksi epidemiologis riil maupun untuk pengambilan keputusan kesehatan publik.

---

## ✨ Sorotan

- 📈 **Model SEIRD lengkap** dengan transmisi bergantung waktu β(t) untuk intervensi.
- 🧮 **Bilangan reproduksi efektif Rₜ** dilacak sepanjang waktu.
- 🌀 **Ruang fase 3D** — trayektori (S, I, R) dengan gradien waktu, dapat di-*pan*/rotasi.
- 🎲 **Simulasi stokastik** (tau-leaping) — 40 realisasi acak vs deterministik.
- 🗺️ **Surface 3D multi-parameter** — sweep (β × durasi sakit) → 784 simulasi.
- 🛡️ **Perbandingan 5 vaksin** — Pfizer, Moderna, AstraZeneca, Sputnik V, Sinovac.
- 🧬 **Struktur molekuler 3D interaktif** — virion SARS-CoV-2, heliks ganda, genom RNA.

---

## 🔬 Model SEIRD

Populasi dibagi ke dalam lima kompartemen:

| Simbol | Kompartemen | Makna |
|:---:|---|---|
| **S** | Susceptible | Rentan |
| **E** | Exposed | Terpapar (laten, belum menular) |
| **I** | Infectious | Menular aktif |
| **R** | Recovered | Sembuh & imun |
| **D** | Deceased | Meninggal |

Sistem persamaan diferensial:

```
dS/dt = -β(t)·S·I/N - ν·S
dE/dt =  β(t)·S·I/N - σ·E
dI/dt =  σ·E - γ·I - μ·ρ·I
dR/dt =  γ·I + ν·S
dD/dt =  μ·ρ·I
```

dengan **R₀ = β / γ**, σ = laju inkubasi, μ = *case fatality ratio*, ν = laju vaksinasi.

---

## 📑 Struktur Notebook

| # | Bagian | Isi |
|:---:|---|---|
| 1 | **Pendahuluan** | Latar belakang model kompartemen & R₀ |
| 2 | **Setup** | Tema visual gelap + colormap kustom |
| 3 | **Parameter** | Kelas `EpiParams` (dataclass terpusat) |
| 4 | **Model SIR** | Pemanasan konseptual |
| 5 | **Model SEIRD** | Sistem ODE lengkap dengan β(t) |
| 6 | **Trayektori** | Insidensi vs prevalensi, mortalitas |
| 7 | **Ruang Fase 3D** | Manifold epidemi (S, I, R) — 4 sudut pandang |
| 8 | **Sensitivitas** | Sweep β, γ, σ |
| 9 | **Stokastik** | Tau-leaping, 40 realisasi |
| 10 | **Heatmap & Surface 3D** | Respons multi-parameter (β × γ) |
| 11 | **Skenario Intervensi** | Lockdown & vaksinasi |
| 11½ | **Struktur Molekuler 3D** | Virion SARS-CoV-2, heliks ganda, genom RNA |
| 11¾ | **Perbandingan Vaksin** | 5 vaksin + model SEIRD-V |
| 12 | **Kesimpulan** | Temuan, keterbatasan, pengembangan |

---

## 🛡️ Perbandingan Vaksin

Efikasi uji klinis fase-3 yang dimodelkan (rentang literatur awal):

| Vaksin | Platform | Efikasi |
|---|---|:---:|
| **Pfizer-BioNTech** | mRNA | ~95% |
| **Moderna** | mRNA | ~94% |
| **Sputnik V** | Viral vector | ~92% |
| **AstraZeneca** | Viral vector | ~70% |
| **Sinovac** | Virus inaktivasi | ~51% |

> Angka tidak langsung dapat dibandingkan — tiap uji memakai endpoint, populasi, dan varian dominan berbeda.

---

## 📦 Instalasi & Menjalankan

```bash
# 1. Pasang dependensi
pip install numpy scipy matplotlib pandas seaborn plotly notebook ipykernel

# 2. Buka notebook
jupyter notebook covid19_seird_3d.ipynb
```

Lalu jalankan **`Kernel → Restart & Run All`**.

> [!TIP]
> Visualisasi 3D interaktif (virion, ruang fase, heliks) dirender dengan **Plotly** — dapat di-*pan*, dirotasi, dan di-*zoom* langsung di notebook.

---

## 📚 Dependensi

| Paket | Fungsi |
|---|---|
| `numpy` | Komputasi numerik & array |
| `scipy` | Integrasi ODE (`solve_ivp`) |
| `matplotlib` | Plot 2D + surface/wireframe 3D |
| `pandas` | Tabel data & ringkasan |
| `seaborn` | Styling statistik tambahan |
| `plotly` | Visualisasi 3D interaktif |

---

## 🔑 Temuan Utama

1. **R₀ adalah pendorong dominan** — kenaikan β menggeser kurva dari datar ke puncak tajam, sangat non-linear.
2. **Periode laten memperlambat tetapi tidak mencegah** epidemi — menggeser puncak tanpa banyak menurunkan tingginya.
3. **Stokastisitas penting saat kasus kecil** — sebagian wabah bisa padam secara kebetulan.
4. **Intervensi terukur menyelamatkan nyawa** — lockdown ketat memangkas tinggi puncak (*flattening the curve*).

---

<div align="center">

**Bagian dari repositori [`bioinformatics`](./README.md) · dibuat dengan 🧬 untuk pembelajaran**

</div>
