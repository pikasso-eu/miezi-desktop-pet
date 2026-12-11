"""ComfyUI-Anbindung: fuehrt ein in ComfyUI gespeichertes UI-Workflow im API-Format aus.

Uebertraegt das in ComfyUI gespeicherte Workflow `esel_img2img_pixelart_comfyui`
(UI-Format mit nodes/links) in das API-Format (class_type/inputs), laedt ein
Quellbild hoch, queue-t den Prompt und holt das gerenderte Bild zurueck.

Beispiel (im Projektordner):
    python tools/comfy_run.py --image .tmp/esel_src.png
    python tools/comfy_run.py --image .tmp/esel_src.png --denoise 0.55 --seed 42

Endpunkte: http://127.0.0.1:8188  (POST /upload/image, POST /prompt, GET /history, GET /view)
"""
import argparse
import json
import mimetypes
import os
import random
import sys
import time
import urllib.parse
import urllib.request

SERVER = os.environ.get("COMFY_SERVER", "http://127.0.0.1:8188")
UI_WORKFLOW = ("/Users/varnholt/Programmieren/ComfyUI/ComfyUI/ComfyUI/"
               "user/default/workflows/esel_img2img_pixelart_comfyui.json")


# ------------------------------------------------------------------ HTTP-Helfer
def get(path):
    with urllib.request.urlopen(SERVER + path, timeout=30) as r:
        return json.load(r)


def post_json(path, payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(SERVER + path, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def upload_image(file_path):
    """Multipart-Upload nach /upload/image; liefert den ComfyUI-internen Dateinamen."""
    boundary = "----eselcomfy"
    fname = os.path.basename(file_path)
    ctype = mimetypes.guess_type(fname)[0] or "image/png"
    with open(file_path, "rb") as f:
        blob = f.read()
    body = b"".join([
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; "
        f"filename=\"{fname}\"\r\nContent-Type: {ctype}\r\n\r\n".encode(),
        blob,
        f"\r\n--{boundary}--\r\n".encode(),
    ])
    req = urllib.request.Request(SERVER + "/upload/image", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["name"]


# ----------------------------------------------------- UI-Workflow -> API-Graph
def ui_widget(ui, node_id, index):
    """widgets_values des UI-Nodes mit id == node_id an Position index."""
    for n in ui["nodes"]:
        if n["id"] == node_id:
            return n["widgets_values"][index]
    raise KeyError(node_id)


def build_api_graph(ui, image_name, seed, denoise=None):
    ckpt = ui_widget(ui, 1, 0)
    pos = ui_widget(ui, 4, 0)
    neg = ui_widget(ui, 5, 0)
    steps, cfg = ui_widget(ui, 6, 2), ui_widget(ui, 6, 3)
    sampler, sched = ui_widget(ui, 6, 4), ui_widget(ui, 6, 5)
    den = denoise if denoise is not None else ui_widget(ui, 6, 6)
    prefix = ui_widget(ui, 8, 0)
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
        "2": {"class_type": "LoadImage", "inputs": {"image": image_name}},
        "3": {"class_type": "VAEEncode", "inputs": {"pixels": ["2", 0], "vae": ["1", 2]}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": pos, "clip": ["1", 1]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["1", 1]}},
        "6": {"class_type": "KSampler", "inputs": {
            "model": ["1", 0], "positive": ["4", 0], "negative": ["5", 0],
            "latent_image": ["3", 0], "seed": seed, "steps": steps, "cfg": cfg,
            "sampler_name": sampler, "scheduler": sched, "denoise": den}},
        "7": {"class_type": "VAEDecode", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}},
        "8": {"class_type": "SaveImage", "inputs": {"images": ["7", 0], "filename_prefix": prefix}},
    }


# ----------------------------------------------------------------------- Ausfuehrung
def run(graph, out_path, timeout_s=900):
    t0 = time.time()
    res = post_json("/prompt", {"prompt": graph, "client_id": "dsh-esel"})
    prompt_id = res["prompt_id"]
    print(f"gequeuet: prompt_id={prompt_id}", flush=True)
    while time.time() - t0 < timeout_s:
        hist = get("/history/" + prompt_id)
        if prompt_id in hist:
            outputs = hist[prompt_id].get("outputs", {})
            if "8" in outputs and outputs["8"].get("images"):
                img = outputs["8"]["images"][0]
                q = urllib.parse.urlencode({"filename": img["filename"],
                                            "subfolder": img.get("subfolder", ""),
                                            "type": img.get("type", "output")})
                with urllib.request.urlopen(f"{SERVER}/view?{q}", timeout=60) as r:
                    blob = r.read()
                with open(out_path, "wb") as f:
                    f.write(blob)
                print(f"fertig in {time.time()-t0:.0f}s: {img['filename']} "
                      f"({len(blob)//1024} KB) -> {out_path}", flush=True)
                return out_path
        status = get("/history/" + prompt_id).get(prompt_id, {}).get("status")
        if status and status.get("status_str") == "error":
            raise RuntimeError(f"ComfyUI-Fehler: {json.dumps(status)[:500]}")
        time.sleep(3)
    raise TimeoutError(f"Prompt {prompt_id} nach {timeout_s}s nicht fertig")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--image", required=True, help="Quellbild (PNG) fuer img2img")
    ap.add_argument("--seed", type=int, default=None, help="fest Seed (Default: zufaellig)")
    ap.add_argument("--denoise", type=float, default=None, help="denoise (Default: aus Workflow)")
    ap.add_argument("--out", default=".tmp/esel_pixelart_out.png", help="Zieldatei")
    a = ap.parse_args()

    try:
        get("/system_stats")
    except Exception as e:
        sys.exit(f"ComfyUI nicht erreichbar unter {SERVER}: {e}")

    ui = json.load(open(UI_WORKFLOW))
    name = upload_image(a.image)
    print(f"hochgeladen nach ComfyUI-Input: {name}", flush=True)
    seed = a.seed if a.seed is not None else random.randrange(2**63)
    graph = build_api_graph(ui, name, seed, a.denoise)
    api_path = os.path.join(os.path.dirname(a.out) or ".", "esel_img2img_pixelart_api.json")
    with open(api_path, "w", encoding="utf-8") as f:
        json.dump(graph, f, ensure_ascii=False, indent=2)
    run(graph, a.out)


if __name__ == "__main__":
    main()
