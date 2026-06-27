# 🎨 PixelForge AI — Image Generation Tool

Advanced AI image generator using Flux.1 model via HuggingFace API.

---

## ✨ Features
- 🤖 4 Models: Flux Schnell, Flux Dev, SDXL, Playground
- 🎨 11 Styles: Photorealistic, Anime, Oil Painting, Cyberpunk, Fantasy, etc
- 📐 6 Canvas Sizes: Square, Wide, Portrait, Cinema, etc
- ⚙️ Advanced Settings: Steps, Guidance Scale
- 🕐 History: Last 50 images saved
- ⬇️ Download generated images

---

## 🚀 Setup

### Step 1 — Get HuggingFace API Key (FREE)
```
1. huggingface.co par jao
2. Sign up (free)
3. Settings → Access Tokens → New Token
4. "Read" permission kaafi hai
5. Copy: hf_xxxxxxxxxxxxxxxxx
```

### Step 2 — app.py mein key lagao (Line 14)
```python
HF_API_KEY = "hf_xxxxxxxxxxxxxxxxx"
```

### Step 3 — Install & Run
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Step 4 — Open
```
http://localhost:5000
```

---

## 🎨 Models

| Model | Speed | Quality | Best For |
|---|---|---|---|
| Flux Schnell | ⚡ 5-10s | ⭐⭐⭐⭐ | Quick generation |
| Flux Dev | 🐢 20-30s | ⭐⭐⭐⭐⭐ | Best quality |
| SDXL | 🐢 20-30s | ⭐⭐⭐⭐ | General purpose |
| Playground | 🐢 20-30s | ⭐⭐⭐⭐ | Artistic |

---

## ⚠️ Troubleshooting

| Error | Fix |
|---|---|
| Model loading (503) | Wait 20s, try again |
| Invalid API key (401) | Check HF key |
| Rate limit (429) | Wait 1 minute |
| Timeout | Try Flux Schnell (fastest) |

---

Built with Flask + HuggingFace Inference API
