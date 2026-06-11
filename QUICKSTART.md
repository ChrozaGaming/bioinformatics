# BioMol3D — Quick Start Guide

## Installation

```bash
pip install -r requirements.txt
# MP4/browser features:
brew install ffmpeg              # for MP4 output
pip install plotly              # for interactive HTML browser viewer
```

All Python deps (numpy, matplotlib, scipy, Pillow) are already on macOS. Plotly is optional but recommended.

## Examples (copy & paste these)

### 1. Paracetamol (acetaminophen) — Pink pharmaceutical view ⭐

```bash
python main.py paracetamol
```

Opens a beautiful pink-themed 3D viewer in your browser. Drag to rotate, scroll to zoom, hover atoms for labels. See [PARACETAMOL.md](PARACETAMOL.md) for detailed structure info.

### 2. DNA helix — Animated GIF

```bash
# Your own sequence
python main.py dna --sequence ATGCGCTAGCTAGCGGATCC

# Random 40 bp, synthwave theme, build-up animation
python main.py dna --length 40 --theme synthwave --mode build --frames 90

# Output: dna_helix.gif (1.7 MB)
```

### 3. Caffeine — Spinning 3D, mouse-draggable window

```bash
python main.py molecule --name caffeine --interactive
```

Native window opens. Left-drag to rotate, scroll to zoom. Close window to exit.

### 4. Molecule to MP4

```bash
python main.py molecule --name benzene --format mp4 --frames 60 --fps 30
# Output: benzene.mp4 (very small, shareable)
```

### 5. Still image (PNG, high-res)

```bash
python main.py dna --length 24 --still -o helix.png --theme midnight
# Output: helix.png
```

## All Molecules Available

```bash
python main.py list
```

Output:
```
Molecules: ammonia, benzene, caffeine, ethanol, methane, paracetamol, water
Themes:    midnight, neon, paper, synthwave
```

Use any molecule:
```bash
python main.py molecule --name paracetamol --html para.html
python main.py molecule --name caffeine --interactive --theme synthwave
python main.py molecule --name benzene --still -o benzene.png
```

## Themes

- **neon** (default) — deep-space cyan/magenta glow
- **midnight** — soft scientific midnight blue
- **synthwave** — high-energy pink/cyan
- **paper** — clean light theme for slides

```bash
python main.py dna --length 20 --theme synthwave --interactive
```

## Python API (programmatic)

```python
from biomol3d import DNAHelix, get_molecule, export_html_paracetamol, render_animation

# DNA helix
helix = DNAHelix("ATGCGCTAGCTAGC")
render_animation(helix, "helix.gif", theme="neon", frames=120)

# Paracetamol (special pink viewer)
export_html_paracetamol("paracetamol.html", auto_open=True)

# Any molecule
mol = get_molecule("caffeine")
render_animation(mol, "caffeine.gif", theme="synthwave", mode="spin")
```

## File Outputs

| Format | Flag | Use | Size |
|--------|------|-----|------|
| GIF | default | loops, small-ish | ~1–2 MB |
| MP4 | `--format mp4` | compact, play anywhere | ~0.5 MB |
| PNG | `--still` | one frame, high-quality | ~100 KB |
| HTML | `--html` | interactive browser, drag/zoom | ~4.6 MB |

## Command Reference

```bash
# DNA/RNA
python main.py dna --sequence ATGCGCTAGC         # from sequence
python main.py dna --length 40 --rna             # random RNA
python main.py dna --length 20 --interactive     # draggable window

# Molecules
python main.py molecule --name caffeine          # default: GIF
python main.py molecule --name benzene --html    # browser viewer
python main.py molecule --name paracetamol -i    # window

# Output options
python main.py dna --length 24 --still -o out.png
python main.py dna --length 24 --format mp4
python main.py dna --length 24 --frames 60 --fps 30

# Themes
python main.py dna --length 20 --theme synthwave
python main.py dna --length 20 --theme midnight

# View options
python main.py dna --length 20 --elev 20 --azim 60  # camera angle
python main.py dna --length 20 --mode build         # grow while rotating

# Utilities
python main.py list                                 # show available
python main.py paracetamol                         # special shortcut
```

## Troubleshooting

**Q: `--interactive` doesn't open a window**
- macOS matplotlib backend needs to be native. Try:
  ```bash
  python3 -c "import matplotlib; matplotlib.use('macosx')"
  ```

**Q: `--html` gives "Plotly is not installed"**
- Install Plotly:
  ```bash
  pip install plotly
  ```

**Q: MP4 output gives ffmpeg error**
- Install ffmpeg:
  ```bash
  brew install ffmpeg
  ```

**Q: Want to add my own molecule?**
- Edit `biomol3d/molecules.py`, add a builder function with atom coords & bonds, register in `_BUILDERS`.

## Next Steps

- Read [PARACETAMOL.md](PARACETAMOL.md) for a detailed walk-through of a real molecule
- Check [README.md](README.md) for full documentation
- Explore the source: `biomol3d/` (well-commented, modular design)

---

Made with 🧬 in BioMol3D.
