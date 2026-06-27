"""
AI Image Generation Tool
Model: Flux.1-schnell (Hugging Face — Free)
Backend: Flask + Python
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import requests
import base64
import json
import os
import time
from datetime import datetime

app = Flask(__name__, static_folder=".")
CORS(app)

# ─────────────────────────────────────────
# CONFIG — Get free key at huggingface.co
# ─────────────────────────────────────────
HF_API_KEY = "your hf_api_key here"   # hf_xxxxxxxxxxxx

# Models (all free on HuggingFace)
MODELS = {
    "flux-schnell":  "black-forest-labs/FLUX.1-schnell",
    "sdxl":          "stabilityai/stable-diffusion-xl-base-1.0",
    "sd2":           "stabilityai/stable-diffusion-2-1",
    "dreamshaper":   "Lykon/dreamshaper-8",
}

# History file
HISTORY_FILE = "image_history.json"


# ─────────────────────────────────────────
# HISTORY MANAGEMENT
# ─────────────────────────────────────────
def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return []

def save_to_history(entry):
    history = load_history()
    history.insert(0, entry)
    history = history[:50]  # keep last 50
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)


# ─────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/generate", methods=["POST"])
def generate():
    data     = request.json
    prompt   = data.get("prompt", "").strip()
    negative = data.get("negative_prompt", "")
    model_key= data.get("model", "flux-schnell")
    style    = data.get("style", "")
    width    = int(data.get("width", 1024))
    height   = int(data.get("height", 1024))
    steps    = int(data.get("steps", 4))
    guidance = float(data.get("guidance", 3.5))

    if not prompt:
        return jsonify({"error": "Please enter a prompt."}), 400

    # Build enhanced prompt with style
    full_prompt = prompt
    if style:
        style_prompts = {
            "photorealistic": "photorealistic, ultra detailed, 8k, professional photography, sharp focus, cinematic lighting",
            "anime":          "anime style, manga illustration, vibrant colors, detailed anime art, Studio Ghibli inspired",
            "oil-painting":   "oil painting, classical art style, rich textures, brushstrokes visible, museum quality, Renaissance",
            "watercolor":     "watercolor painting, soft washes, delicate brush strokes, artistic, dreamy atmosphere",
            "cyberpunk":      "cyberpunk style, neon lights, futuristic city, dark atmosphere, blade runner aesthetic, rain",
            "fantasy":        "epic fantasy art, magical, dramatic lighting, detailed environment, concept art, artstation",
            "minimalist":     "minimalist design, clean lines, simple composition, modern aesthetic, white background",
            "horror":         "dark horror style, eerie atmosphere, dramatic shadows, unsettling, cinematic, dark fantasy",
            "3d-render":      "3D render, octane render, highly detailed, subsurface scattering, global illumination, 4k",
            "sketch":         "pencil sketch, hand drawn, detailed linework, artistic, black and white sketch, charcoal",
        }
        full_prompt = f"{prompt}, {style_prompts.get(style, '')}"

    model_id = MODELS.get(model_key, MODELS["flux-schnell"])
    api_url  = f"https://router.huggingface.co/hf-inference/models/{model_id}"

    headers = {
        "Authorization": f"Bearer {HF_API_KEY}",
        "Content-Type":  "application/json",
        "x-wait-for-model": "true"
    }

    # Payload (Flux vs SD different params)
    if "flux" in model_key:
        payload = {
            "inputs": full_prompt,
            "parameters": {
                "num_inference_steps": steps,
                "guidance_scale":      guidance,
                "width":               width,
                "height":              height,
            }
        }
    else:
        payload = {
            "inputs": full_prompt,
            "parameters": {
                "negative_prompt":     negative or "blurry, low quality, distorted, ugly",
                "num_inference_steps": max(steps, 20),
                "guidance_scale":      7.5,
                "width":               width,
                "height":              height,
            }
        }

    try:
        start_time = time.time()
        response   = requests.post(api_url, headers=headers, json=payload, timeout=120)
        gen_time   = round(time.time() - start_time, 1)

        if response.status_code == 200:
            # Convert image bytes to base64
            img_b64 = base64.b64encode(response.content).decode("utf-8")

            # Save to history
            entry = {
                "id":        int(time.time()),
                "prompt":    prompt,
                "full_prompt": full_prompt,
                "model":     model_key,
                "style":     style,
                "width":     width,
                "height":    height,
                "image":     img_b64,
                "gen_time":  gen_time,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            save_to_history(entry)

            return jsonify({
                "image":    img_b64,
                "gen_time": gen_time,
                "model":    model_key,
                "id":       entry["id"]
            })

        elif response.status_code == 404:
            return jsonify({"error": f"Model '{model_key}' not found. Try SDXL or SD 2.1 model."}), 404
            return jsonify({"error": "Model is loading, please wait 20 seconds and try again."}), 503
        elif response.status_code == 401:
            return jsonify({"error": "Invalid API key. Check your HuggingFace key."}), 401
        elif response.status_code == 429:
            return jsonify({"error": "Rate limit hit. Wait a minute and try again."}), 429
        else:
            try:
                err = response.json()
                return jsonify({"error": err.get("error", f"API error {response.status_code}")}), 500
            except:
                return jsonify({"error": f"API error {response.status_code}"}), 500

    except requests.exceptions.Timeout:
        return jsonify({"error": "Request timed out. Model may be busy — try again."}), 504
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/history")
def history():
    h = load_history()
    # Return without full image data for list view (too heavy)
    light = [{k:v for k,v in item.items() if k != "image"} for item in h]
    return jsonify(light)


@app.route("/history/<int:image_id>")
def get_image(image_id):
    h = load_history()
    for item in h:
        if item["id"] == image_id:
            return jsonify(item)
    return jsonify({"error": "Image not found"}), 404


@app.route("/clear_history", methods=["POST"])
def clear_history():
    with open(HISTORY_FILE, "w") as f:
        json.dump([], f)
    return jsonify({"message": "History cleared!"})


@app.route("/models")
def get_models():
    return jsonify(list(MODELS.keys()))


if __name__ == "__main__":
    app.run(debug=True, port=5000)