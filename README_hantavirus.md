<div align="center">

# 🐭🦠 Hantavirus Simulator — Studi Kasus Zoonosis

### Dinamika Reservoir Tikus, Forcing Iklim, Penyebaran Spasial & Spillover ke Manusia

*Simulator epidemiologi hantavirus berbasis model Abramson–Kenkre, lengkap dengan animasi 3D, struktur virion interaktif, dan simulator partikel.*

<br>

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)

![Model](https://img.shields.io/badge/model-Abramson--Kenkre-blue?style=flat-square)
![Notebook](https://img.shields.io/badge/notebook-52%20sel-success?style=flat-square)
![Status](https://img.shields.io/badge/status-selesai-brightgreen?style=flat-square)

📄 **Berkas:** `hantavirus_simulator.ipynb`

</div>

---

## 📖 Tentang Notebook

Notebook ini memodelkan dinamika **hantavirus** — penyakit **zoonosis** yang ditularkan terutama dari **tikus liar** ke manusia (jarang antar-manusia). Berbeda dari COVID-19, dinamika hantavirus dikendalikan oleh **daya dukung lingkungan (carrying capacity)**, bukan kontak sosial. Notebook menggunakan **model Abramson–Kenkre** sebagai inti, lalu memperluasnya ke ranah **iklim**, **spasial**, dan **manusia**, dilengkapi **animasi 3D**, **simulator interaktif**, dan **struktur virion 3D**.

> [!NOTE]
> Studi ini bersifat **edukatif/replikasi**. Parameter mengacu pada literatur (terutama Abramson & Kenkre 2002 dan ekologi *Peromyscus*) yang disederhanakan. **Bukan** alat prediksi wabah riil. Untuk informasi kesehatan, rujuk WHO/CDC.

---

## 🆚 Kenapa Beda dari COVID-19?

| Aspek | COVID-19 (SEIRD) | Hantavirus (Abramson–Kenkre) |
|---|---|---|
| **Penularan utama** | Manusia → manusia | Tikus → tikus, lalu tikus → manusia |
| **Reservoir** | — (manusia sendiri) | Populasi tikus liar |
| **Penggerak utama** | Kontak sosial, R₀ | **Carrying capacity lingkungan (K)** |
| **Dampak iklim** | Tidak langsung | **Sangat langsung** (hujan → vegetasi → tikus) |
| **Ambang wabah** | R₀ > 1 | **K > Kᶜ** (carrying capacity kritis) |

> Inti perbedaan: pada hantavirus terdapat **carrying capacity kritis Kᶜ** — di bawahnya infeksi **punah**, di atasnya infeksi **menetap**. El Niño menaikkan K melewati Kᶜ → ledakan tikus → lonjakan risiko bagi manusia (replikasi wabah *Four Corners* 1993).

---

## ✨ Sorotan

- 🐭 **Model Abramson–Kenkre** — dinamika SI reservoir tikus dengan *carrying capacity*.
- 📉 **Carrying capacity kritis Kᶜ** — diagram bifurkasi & ambang kepunahan infeksi.
- 🌦️ **Forcing iklim K(t)** — siklus musim + El Niño/ENSO → wabah episodik.
- 🗺️ **Model spasial reaction-diffusion** — refugia & gelombang berjalan (2D).
- 🎬 **Animasi 3D penyebaran** — surface bergerak + heatmap dwi-panel (play/pause).
- 👤 **Spillover ke manusia** — model SEID, kasus HPS (CFR ~38%).
- 🎛️ **Simulator interaktif** — slider `ipywidgets` untuk semua parameter.
- 🦠 **Virion hantavirus 3D** — spike tetramerik Gn-Gc, genom trisegmen S/M/L, simulator partikel aerosol.

---

## 🔬 Model Abramson–Kenkre

Populasi tikus dibagi dua: **rentan** (Mₛ) dan **terinfeksi** (Mᵢ).

```
dMs/dt = b·M - c·Ms - Ms·M/K - a·Ms·Mi
dMi/dt =       - c·Mi - Mi·M/K + a·Ms·Mi
```

dengan M = Mₛ + Mᵢ. **Carrying capacity kritis:**

```
Kᶜ = b / (a·(b - c))
```

- **K < Kᶜ** → infeksi **punah** (Mᵢ* = 0)
- **K > Kᶜ** → infeksi **menetap**, Mᵢ* naik linear terhadap K

dengan b = laju kelahiran, c = laju kematian, a = laju penularan antar-tikus, K = carrying capacity.

---

## 📑 Struktur Notebook

| # | Bagian | Isi |
|:---:|---|---|
| 1–2 | **Pendahuluan** | Apa itu hantavirus (HPS/HFRS, Four Corners 1993), kenapa beda dari COVID |
| 3–4 | **Setup & Parameter** | Tema visual + kelas `HantaParams` (~40 parameter, 6 kategori) |
| 5–6 | **Model & Kᶜ** | Abramson–Kenkre + diagram bifurkasi carrying capacity kritis |
| 7–8 | **Forcing Iklim** | K(t) musim + El Niño → dinamika temporal & wabah episodik |
| 9 | **Model Spasial** | Reaction-diffusion 2D, refugia, gelombang berjalan |
| 10 | **Animasi 3D** | Penyebaran spasial (surface 3D + heatmap dwi-panel) |
| 11 | **Spillover Manusia** | Model SEID, kasus HPS & mortalitas |
| 12 | **Simulator Interaktif** | Slider `ipywidgets` (parameter + waktu spasial) |
| 13 | **Sensitivitas** | Sweep multi-parameter + surface 3D |
| 14 | **Ruang Fase 3D** | Trayektori (Mₛ, Mᵢ, K) interaktif |
| 14½ | **Struktur Virion 3D** | Virion hantavirus, kisi spike, genom S/M/L, simulator partikel |
| 15 | **Kesimpulan** | Temuan, keterbatasan, pengembangan |

---

## 🦠 Struktur Virion Hantavirus

Morfologi khas hantavirus (berbeda dari SARS-CoV-2):

| Komponen | Keterangan |
|---|---|
| **Bentuk** | Bulat/pleomorfik, **80–160 nm** |
| **Spike Gn-Gc** | Kompleks **tetramerik (simetri-4)**, tersusun **kisi kotak** |
| **Protein N** | Nukleokapsid — RNP heliks berbentuk batang |
| **Genom** | **3 segmen**: S (→N), M (→Gn/Gc), L (→RdRp) |
| **Matriks** | **Tidak ada** |

---

## 📦 Instalasi & Menjalankan

```bash
# 1. Pasang dependensi
pip install numpy scipy matplotlib pandas plotly notebook ipykernel ipywidgets

# 2. Buka notebook
jupyter notebook hantavirus_simulator.ipynb
```

Lalu jalankan **`Kernel → Restart & Run All`**.

> [!IMPORTANT]
> Slider interaktif (`ipywidgets`) memerlukan **kernel Jupyter aktif**. Visualisasi 3D & animasi (`Plotly`) dapat di-*pan*/rotasi/zoom dan tetap berfungsi di notebook tersimpan.

---

## 📚 Dependensi

| Paket | Fungsi |
|---|---|
| `numpy` | Komputasi numerik & array |
| `scipy` | Integrasi ODE (`solve_ivp`), Laplacian spasial |
| `matplotlib` | Plot 2D, surface 3D, animasi (`FuncAnimation`) |
| `pandas` | Tabel data & ringkasan |
| `plotly` | Virion 3D & ruang fase interaktif |
| `ipywidgets` | Slider simulator interaktif |

---

## 🔑 Temuan Utama

1. **Carrying capacity adalah penggerak utama** — ada ambang kritis Kᶜ; di bawahnya infeksi punah, di atasnya menetap.
2. **Iklim mengarahkan wabah** — El Niño/ENSO membuat K(t) melintasi Kᶜ → wabah episodik (replikasi *Four Corners* 1993).
3. **Refugia mempertahankan infeksi** — kantong K tinggi jadi reservoir; infeksi menyebar sebagai gelombang berjalan.
4. **Kasus manusia mengikuti dengan jeda** — spillover melonjak setelah puncak tikus; HPS sangat mematikan (CFR ~38%).

---

<div align="center">

**Bagian dari repositori [`bioinformatics`](./README.md) · dibuat dengan 🧬 untuk pembelajaran**

</div>
