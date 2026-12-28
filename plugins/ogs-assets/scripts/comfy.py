#!/usr/bin/env python3
"""Generate images, music and sound effects with a ComfyUI server on your own computer.

  comfy.py check
  comfy.py image "mossy stone wall, top-down, flat even light" --out assets/textures/wall.png --pbr
  comfy.py music "calm forest theme, harp and soft strings" --seconds 60 --out assets/audio/forest.flac
  comfy.py sfx "wooden door creaking open" --seconds 4 --out assets/audio/door.ogg
  comfy.py workflow flux2-klein "a red barn"

ComfyUI runs separately (Comfy Desktop or https://github.com/Comfy-Org/ComfyUI). This script
only talks to its HTTP API; it never downloads models. Python 3.9+, standard library only;
--tileable and --pbr also need numpy and Pillow, other audio formats than FLAC need ffmpeg.

Exit codes: 0 done, 1 generation failed, 2 setup problem (server, model files, arguments).
"""
import argparse
import json
import os
import secrets
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ledger import record  # noqa: E402

DEFAULT_URLS = ("http://127.0.0.1:8188", "http://127.0.0.1:8000")
LOCAL_HOSTS = ("127.0.0.1", "localhost", "::1")
HF = "https://huggingface.co/Comfy-Org"

PRESETS = {
    "flux2-klein": {
        "kind": "image",
        "label": "FLUX.2 [klein] 4B distilled",
        "license": "Apache-2.0",
        "download": "about 16 GB",
        "files": [
            ("diffusion_models", "flux-2-klein-4b.safetensors",
             HF + "/flux2-klein/resolve/main/split_files/diffusion_models/flux-2-klein-4b.safetensors"),
            ("text_encoders", "qwen_3_4b.safetensors",
             HF + "/flux2-klein/resolve/main/split_files/text_encoders/qwen_3_4b.safetensors"),
            ("vae", "flux2-vae.safetensors",
             HF + "/flux2-dev/resolve/main/split_files/vae/flux2-vae.safetensors"),
        ],
    },
    "z-image-turbo": {
        "kind": "image",
        "label": "Z-Image-Turbo",
        "license": "Apache-2.0",
        "download": "about 21 GB",
        "files": [
            ("diffusion_models", "z_image_turbo_bf16.safetensors",
             HF + "/z_image_turbo/resolve/main/split_files/diffusion_models/z_image_turbo_bf16.safetensors"),
            ("text_encoders", "qwen_3_4b.safetensors",
             HF + "/z_image_turbo/resolve/main/split_files/text_encoders/qwen_3_4b.safetensors"),
            ("vae", "ae.safetensors", HF + "/z_image_turbo/resolve/main/split_files/vae/ae.safetensors"),
        ],
    },
    "ace-step": {
        "kind": "music",
        "label": "ACE-Step 1.5 turbo",
        "license": "MIT",
        "download": "one all-in-one file",
        "files": [
            ("checkpoints", "ace_step_1.5_turbo_aio.safetensors",
             HF + "/ace_step_1.5_ComfyUI_files/resolve/main/checkpoints/ace_step_1.5_turbo_aio.safetensors"),
        ],
    },
    "sa3-sfx": {
        "kind": "sfx",
        "label": "Stable Audio 3 Small SFX",
        "license": "Stability AI Community License: commercial use free below USD 1M annual revenue, registration required",
        "download": "about 3.4 GB",
        "files": [
            ("checkpoints", "stable_audio_3_small_sfx.safetensors",
             HF + "/stable-audio-3/resolve/main/checkpoints/stable_audio_3_small_sfx.safetensors"),
            ("text_encoders", "t5gemma_b_b_ul2.safetensors",
             HF + "/stable-audio-3/resolve/main/text_encoders/t5gemma_b_b_ul2.safetensors"),
        ],
    },
}

KEYS = [f"{root} {mode}" for mode in ("major", "minor")
        for root in ("C", "C#", "Db", "D", "D#", "Eb", "E", "F", "F#", "Gb", "G", "G#", "Ab", "A", "A#", "Bb", "B")]


class SetupError(Exception):
    """Something the person has to fix before anything can be generated (exit code 2)."""


class GenerationError(Exception):
    """The server accepted the request but could not finish it (exit code 1)."""


def node(class_type, **inputs):
    return {"class_type": class_type, "inputs": inputs}


def flux2_klein_graph(files, params):
    width, height = params["width"], params["height"]
    return {
        "model": node("UNETLoader", unet_name=files["diffusion_models"], weight_dtype="default"),
        "clip": node("CLIPLoader", clip_name=files["text_encoders"], type="flux2", device="default"),
        "vae": node("VAELoader", vae_name=files["vae"]),
        "positive": node("CLIPTextEncode", clip=["clip", 0], text=params["prompt"]),
        "negative": node("ConditioningZeroOut", conditioning=["positive", 0]),
        "guider": node("CFGGuider", model=["model", 0], positive=["positive", 0], negative=["negative", 0],
                       cfg=1.0),
        "noise": node("RandomNoise", noise_seed=params["seed"]),
        "sampler": node("KSamplerSelect", sampler_name="euler"),
        "sigmas": node("Flux2Scheduler", steps=4, width=width, height=height),
        "latent": node("EmptyFlux2LatentImage", width=width, height=height, batch_size=params["count"]),
        "sample": node("SamplerCustomAdvanced", noise=["noise", 0], guider=["guider", 0], sampler=["sampler", 0],
                       sigmas=["sigmas", 0], latent_image=["latent", 0]),
        "decode": node("VAEDecode", samples=["sample", 0], vae=["vae", 0]),
        "save": node("SaveImage", images=["decode", 0], filename_prefix="ogs/image"),
    }


def z_image_turbo_graph(files, params):
    return {
        "model": node("UNETLoader", unet_name=files["diffusion_models"], weight_dtype="default"),
        "clip": node("CLIPLoader", clip_name=files["text_encoders"], type="lumina2", device="default"),
        "vae": node("VAELoader", vae_name=files["vae"]),
        "positive": node("CLIPTextEncode", clip=["clip", 0], text=params["prompt"]),
        "negative": node("ConditioningZeroOut", conditioning=["positive", 0]),
        "shifted": node("ModelSamplingAuraFlow", model=["model", 0], shift=3.0),
        "latent": node("EmptySD3LatentImage", width=params["width"], height=params["height"],
                       batch_size=params["count"]),
        "sample": node("KSampler", model=["shifted", 0], seed=params["seed"], steps=8, cfg=1.0,
                       sampler_name="res_multistep", scheduler="simple", positive=["positive", 0],
                       negative=["negative", 0], latent_image=["latent", 0], denoise=1.0),
        "decode": node("VAEDecode", samples=["sample", 0], vae=["vae", 0]),
        "save": node("SaveImage", images=["decode", 0], filename_prefix="ogs/image"),
    }


def ace_step_graph(files, params):
    return {
        "checkpoint": node("CheckpointLoaderSimple", ckpt_name=files["checkpoints"]),
        "positive": node("TextEncodeAceStepAudio1.5", clip=["checkpoint", 1], tags=params["prompt"],
                         lyrics=params["lyrics"], seed=params["seed"], bpm=params["bpm"],
                         duration=float(params["seconds"]), timesignature=params["timesignature"],
                         language=params["language"], keyscale=params["key"], generate_audio_codes=True,
                         cfg_scale=2.0, temperature=0.85, top_p=0.9, top_k=0, min_p=0.0),
        "negative": node("ConditioningZeroOut", conditioning=["positive", 0]),
        "shifted": node("ModelSamplingAuraFlow", model=["checkpoint", 0], shift=3.0),
        "latent": node("EmptyAceStep1.5LatentAudio", seconds=float(params["seconds"]), batch_size=1),
        "sample": node("KSampler", model=["shifted", 0], seed=params["seed"], steps=8, cfg=1.0,
                       sampler_name="euler", scheduler="simple", positive=["positive", 0],
                       negative=["negative", 0], latent_image=["latent", 0], denoise=1.0),
        "decode": node("VAEDecodeAudio", samples=["sample", 0], vae=["checkpoint", 2]),
        "save": node("SaveAudioAdvanced", audio=["decode", 0], filename_prefix="ogs/music", format="flac"),
    }


def sa3_sfx_graph(files, params):
    return {
        "checkpoint": node("CheckpointLoaderSimple", ckpt_name=files["checkpoints"]),
        "clip": node("CLIPLoader", clip_name=files["text_encoders"], type="stable_audio", device="default"),
        "positive": node("CLIPTextEncode", clip=["clip", 0], text=params["prompt"]),
        "negative": node("CLIPTextEncode", clip=["clip", 0], text=""),
        "latent": node("EmptyLatentAudio", seconds=float(params["seconds"]), batch_size=1),
        "sample": node("KSampler", model=["checkpoint", 0], seed=params["seed"], steps=8, cfg=1.0,
                       sampler_name="lcm", scheduler="simple", positive=["positive", 0],
                       negative=["negative", 0], latent_image=["latent", 0], denoise=1.0),
        "decode": node("VAEDecodeAudio", samples=["sample", 0], vae=["checkpoint", 2]),
        "save": node("SaveAudioAdvanced", audio=["decode", 0], filename_prefix="ogs/sfx", format="flac"),
    }


GRAPHS = {
    "flux2-klein": flux2_klein_graph,
    "z-image-turbo": z_image_turbo_graph,
    "ace-step": ace_step_graph,
    "sa3-sfx": sa3_sfx_graph,
}


def is_local(url):
    return urllib.parse.urlparse(url).hostname in LOCAL_HOSTS


class Server:
    def __init__(self, url):
        self.url = url.rstrip("/")
        # A proxy from the environment must not swallow requests to this computer.
        handlers = [urllib.request.ProxyHandler({})] if is_local(self.url) else []
        self.opener = urllib.request.build_opener(*handlers)

    def request(self, path, data=None, timeout=60):
        body = None if data is None else json.dumps(data).encode("utf-8")
        headers = {} if data is None else {"Content-Type": "application/json"}
        request = urllib.request.Request(self.url + "/api" + path, data=body, headers=headers)
        with self.opener.open(request, timeout=timeout) as response:
            return response.read()

    def json(self, path, data=None, timeout=60):
        payload = self.request(path, data, timeout)
        return json.loads(payload) if payload else None


def connect(url):
    url = url or os.environ.get("COMFY_URL")
    candidates = [url] if url else list(DEFAULT_URLS)
    for candidate in candidates:
        if urllib.parse.urlparse(candidate).scheme not in ("http", "https"):
            raise SetupError(f"--url must start with http:// or https://, got {candidate}")
        server = Server(candidate)
        try:
            server.stats = server.json("/system_stats", timeout=5)
        except (OSError, ValueError):
            continue
        if not isinstance(server.stats, dict) or "system" not in server.stats:
            continue
        if not is_local(candidate):
            print("Security warning: ComfyUI has no login. Anyone who can reach this server can use it and read "
                  "its files and jobs. Use it only on a network you trust.", file=sys.stderr)
        return server
    raise SetupError(
        "No ComfyUI server answered at " + ", ".join(candidates) + ".\n"
        "Start ComfyUI (Comfy Desktop, or `python main.py` in a manual install), or pass --url / set COMFY_URL."
    )


def find_files(server, preset):
    """Map each model folder to the file name the server lists (it may sit in a subfolder)."""
    found, missing, listings = {}, [], {}
    for folder, name, url in PRESETS[preset]["files"]:
        if folder not in listings:
            try:
                listings[folder] = server.json("/models/" + folder) or []
            except urllib.error.HTTPError:
                listings[folder] = []
        matches = [entry for entry in listings[folder]
                   if entry == name or entry.replace("\\", "/").rsplit("/", 1)[-1] == name]
        if matches:
            found[folder] = name if name in matches else matches[0]
        else:
            missing.append((folder, name, url))
    return found, missing


def describe_missing(preset, missing):
    info = PRESETS[preset]
    lines = [f"{info['label']} is not installed in ComfyUI. Missing files (whole model: {info['download']}):"]
    for folder, name, url in missing:
        lines.append(f"  models/{folder}/{name}\n    {url}")
    lines.append(f"License: {info['license']}")
    lines.append("Read the model card and license first, then download the files into these folders and retry.")
    return "\n".join(lines)


def error_text(payload):
    """Turn ComfyUI's validation response into readable lines."""
    lines = []
    error = payload.get("error") or {}
    if error:
        lines.append(f"{error.get('message', 'error')} {error.get('details', '')}".strip())
    for node_id, info in (payload.get("node_errors") or {}).items():
        for item in info.get("errors", []):
            lines.append(f"  {info.get('class_type', node_id)}: {item.get('message')} {item.get('details', '')}".rstrip())
    return "\n".join(lines) or json.dumps(payload)[:2000]


def submit(server, graph):
    try:
        answer = server.json("/prompt", {"prompt": graph, "client_id": uuid.uuid4().hex})
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", "replace")
        try:
            raise GenerationError("ComfyUI rejected the workflow (update ComfyUI if it does not know a node):\n" + error_text(json.loads(body)))
        except ValueError:
            raise GenerationError(f"ComfyUI answered {error.code}: {body[:500]}")
    return answer["prompt_id"]


def cancel(server, prompt_id):
    for path, data in (("/queue", {"delete": [prompt_id]}), ("/interrupt", {"prompt_id": prompt_id})):
        try:
            server.request(path, data, timeout=5)
        except OSError:
            pass


def wait(server, prompt_id, timeout, poll=1.0):
    start = reported = time.monotonic()
    misses = 0
    while True:
        entry = (server.json("/history/" + prompt_id) or {}).get(prompt_id)
        if entry:
            status = entry.get("status") or {}
            if status.get("status_str") == "error":
                details = [data.get("exception_message", "").strip() for kind, data in status.get("messages", [])
                           if kind == "execution_error"]
                raise GenerationError("ComfyUI could not finish the job: " + (" ".join(details) or "see its log"))
            return entry
        queue = server.json("/queue") or {}
        waiting = [item[1] for key in ("queue_running", "queue_pending") for item in queue.get(key, [])]
        misses = 0 if prompt_id in waiting else misses + 1
        if misses >= 3:
            raise GenerationError("The server no longer knows this job (was ComfyUI restarted?).")
        now = time.monotonic()
        if now - start > timeout:
            cancel(server, prompt_id)
            raise GenerationError(f"No result after {timeout} s; raise --timeout or use a smaller size.")
        if now - reported >= 15:
            print(f"  still working ({int(now - start)} s)...", flush=True)
            reported = now
        time.sleep(poll)


def download(server, item, target):
    query = urllib.parse.urlencode({"filename": item["filename"], "subfolder": item.get("subfolder", ""),
                                    "type": item.get("type", "output")})
    data = server.request("/view?" + query, timeout=300)
    os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(data)
    return target


def run(server, preset, params, timeout, poll=1.0):
    """Submit the preset's graph and return the server's output items."""
    files, missing = find_files(server, preset)
    if missing:
        raise SetupError(describe_missing(preset, missing))
    prompt_id = submit(server, GRAPHS[preset](files, params))
    try:
        entry = wait(server, prompt_id, timeout, poll)
    except KeyboardInterrupt:
        cancel(server, prompt_id)
        raise
    key = "images" if PRESETS[preset]["kind"] == "image" else "audio"
    items = [item for output in entry.get("outputs", {}).values() for item in output.get(key, [])
             if item.get("type", "output") == "output"]
    if not items:
        raise GenerationError("The job finished without a file. ComfyUI may have cached an identical job: "
                              "use another --seed.")
    return items


def numbered(path, index):
    stem, extension = os.path.splitext(path)
    return path if index == 0 else f"{stem}_{index + 1}{extension}"


def refuse_overwrite(paths, overwrite):
    existing = [path for path in paths if os.path.exists(path)]
    if existing and not overwrite:
        raise SetupError("Refusing to overwrite " + ", ".join(existing) + " (add --overwrite to replace).")


def box_mean(values, radius):
    """Mean over a square of side 2 * radius + 1, edges mirrored."""
    import numpy as np

    side = 2 * radius + 1
    total = np.pad(values.astype(np.float64), radius, mode="reflect").cumsum(axis=0).cumsum(axis=1)
    total = np.pad(total, ((1, 0), (1, 0)))
    window = total[side:, side:] - total[:-side, side:] - total[side:, :-side] + total[:-side, :-side]
    return (window / side ** 2).astype(np.float32)


def flatten_lighting(array):
    """Even out slow brightness changes (vignetting, a light from one side), which show when tiled."""
    import numpy as np

    rgb = array.astype(np.float32)
    luminance = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    radius = max(4, min(luminance.shape) // 4)
    base = box_mean(box_mean(luminance, radius), radius)
    gain = np.clip(luminance.mean() / np.maximum(base, 1.0), 0.5, 2.0)
    return np.clip(rgb * gain[..., None], 0, 255)


def cheapest_path(cost):
    """One column per row: the top-to-bottom path of least total cost that also closes on itself."""
    import numpy as np

    rows, columns = cost.shape
    index = np.arange(columns)

    def solve(table, start):
        total = table[0].copy()
        if start is not None:
            total = np.where(index == start, total, np.inf)
        steps = np.zeros(table.shape, np.int8)
        for row in range(1, len(table)):
            choices = np.stack([np.r_[np.inf, total[:-1]], total, np.r_[total[1:], np.inf]])
            best = np.argmin(choices, axis=0)
            total = table[row] + choices[best, index]
            steps[row] = best - 1
        column = int(np.argmin(total)) if start is None else start
        path = np.empty(len(table), np.int64)
        for row in range(len(table) - 1, -1, -1):
            path[row] = column
            column += int(steps[row, column])
        return path

    # A first pass over a wrapped copy finds a good column for both ends.
    pad = min(rows, columns)
    start = int(solve(np.concatenate([cost[-pad:], cost, cost[:pad]]), None)[pad])
    return solve(cost, start)


def join_across(source):
    """Make the left and right edges match by cutting in a half-width shifted copy.

    The shifted copy is continuous across the edges. It replaces the outer parts of the image
    along the path where both versions differ least, so details are not doubled or blurred.
    """
    import numpy as np

    height, width = source.shape[:2]
    shifted = np.roll(source, width // 2, axis=1)
    difference = ((source - shifted) ** 2).sum(axis=2)
    low, high = max(2, int(width * 0.04)), max(8, int(width * 0.30))
    left = low + cheapest_path(difference[:, low:high])
    right = width - high + cheapest_path(difference[:, width - high:width - low])
    columns = np.arange(width, dtype=np.float32)[None, :]
    feather = max(2.0, width / 128)
    inside = (np.clip((columns - left[:, None]) / feather + 0.5, 0, 1)
              * np.clip((right[:, None] - columns) / feather + 0.5, 0, 1))[..., None].astype(np.float32)
    return source * inside + shifted * (1 - inside)


def make_tileable(array):
    """Return a copy of an RGB image (0..255) whose opposite edges match."""
    result = flatten_lighting(array)
    result = join_across(result)
    return join_across(result.transpose(1, 0, 2)).transpose(1, 0, 2)


def pbr_maps(albedo, directx=False):
    """Estimate height, normal and ORM maps from a colour image (values 0..1)."""
    import numpy as np
    from gen_textures import normal_map
    from ogs_surface import box_blur, occlusion

    luminance = albedo[..., :3] @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    width = luminance.shape[1]
    # Subtract slow brightness changes so lighting in the picture does not become relief.
    detail = box_blur(luminance, max(1, width // 512)) - box_blur(luminance, max(4, width // 32))
    low, high = np.percentile(detail, (1, 99))
    height = np.clip((detail - low) / max(float(high - low), 1e-6), 0, 1).astype(np.float32)
    roughness = np.clip(0.85 - 0.25 * (height - 0.5), 0, 1)
    orm = np.stack([occlusion(height, width, 1.5), roughness, np.zeros_like(height)], axis=-1)
    return {"normal": normal_map(height, 0.02, directx), "orm": orm, "height": height}


def process_texture(path, pbr, directx):
    """Keep the original, make the image tileable and optionally derive PBR maps."""
    import numpy as np
    from PIL import Image
    from gen_textures import save

    stem = os.path.splitext(path)[0]
    original = stem + "_original.png"
    os.replace(path, original)
    with Image.open(original) as image:
        pixels = np.asarray(image.convert("RGB"))
    tiled = make_tileable(pixels) / 255.0
    if not pbr:
        return [save(path, tiled), original]
    files = [save(stem + "_albedo.png", tiled)]
    files += [save(f"{stem}_{kind}.png", data) for kind, data in pbr_maps(tiled.astype(np.float32), directx).items()]
    return files + [original]


def image_targets(out, count, tileable, pbr):
    """Every file an image run will write, to check for overwriting before it starts."""
    paths = []
    for index in range(count):
        path = numbered(out, index)
        stem = os.path.splitext(path)[0]
        if pbr:
            paths += [f"{stem}_{kind}.png" for kind in ("albedo", "normal", "orm", "height", "original")]
        else:
            paths.append(path)
            if tileable:
                paths.append(stem + "_original.png")
    return paths


def need_libraries():
    try:
        import numpy  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError:
        raise SetupError("--tileable and --pbr need numpy and Pillow: python3 -m pip install numpy pillow")


def command_image(args):
    if not args.out.lower().endswith(".png"):
        raise SetupError("Images are PNG: give --out a .png name.")
    for name, value in (("--width", args.width), ("--height", args.height)):
        if value % 16 or not 256 <= value <= 2048:
            raise SetupError(f"{name} must be a multiple of 16 between 256 and 2048.")
    if not 1 <= args.count <= 8:
        raise SetupError("--count must be between 1 and 8.")
    tileable = args.tileable or args.pbr
    if tileable:
        need_libraries()
    refuse_overwrite(image_targets(args.out, args.count, tileable, args.pbr), args.overwrite)
    server = connect(args.url)
    params = {"prompt": args.prompt, "width": args.width, "height": args.height, "count": args.count,
              "seed": args.seed}
    items = run(server, args.preset, params, args.timeout)
    written = []
    for index, item in enumerate(items[:args.count]):
        path = download(server, item, numbered(args.out, index))
        written += process_texture(path, args.pbr, args.directx) if tileable else [path]
    notes = f"prompt: {args.prompt}; seed {args.seed}; {args.width}x{args.height}"
    return written, notes + ("; made tileable" if tileable else "")


def command_audio(args, preset):
    extension = os.path.splitext(args.out)[1].lower()
    if extension not in (".flac", ".ogg", ".wav", ".mp3"):
        raise SetupError("--out must end in .flac, .ogg, .wav or .mp3.")
    if extension != ".flac" and not shutil.which("ffmpeg"):
        raise SetupError(f"Writing {extension} needs ffmpeg on the PATH; use a .flac name instead.")
    low, high = (10, 600) if preset == "ace-step" else (1, 120)
    if not low <= args.seconds <= high:
        raise SetupError(f"--seconds must be between {low} and {high}.")
    params = {"prompt": args.prompt, "seconds": args.seconds, "seed": args.seed}
    if preset == "ace-step":
        lyrics = args.lyrics or "[instrumental]"
        if args.lyrics and args.lyrics.startswith("@"):
            with open(args.lyrics[1:], encoding="utf-8") as handle:
                lyrics = handle.read()
        if not 10 <= args.bpm <= 300:
            raise SetupError("--bpm must be between 10 and 300.")
        params.update(lyrics=lyrics, bpm=args.bpm, key=args.key, language=args.language,
                      timesignature=args.timesignature)
    refuse_overwrite([args.out], args.overwrite)
    server = connect(args.url)
    item = run(server, preset, params, args.timeout)[0]
    if extension == ".flac":
        download(server, item, args.out)
    else:
        source = download(server, item, args.out + ".download.flac")
        codec = {".ogg": ["-c:a", "libvorbis", "-q:a", "5"], ".wav": ["-c:a", "pcm_s16le"],
                 ".mp3": ["-c:a", "libmp3lame", "-q:a", "2"]}[extension]
        done = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", source] + codec + [args.out])
        if done.returncode != 0:
            raise GenerationError(f"ffmpeg could not write {args.out}; the audio is in {source}")
        os.remove(source)
    return [args.out], f"prompt: {args.prompt}; seed {args.seed}; {args.seconds} s"


def command_check(args):
    server = connect(args.url)
    system = server.stats.get("system", {})
    print(f"Server: {server.url} (ComfyUI {system.get('comfyui_version', 'unknown')})")
    for device in server.stats.get("devices", []):
        memory = device.get("vram_total") or 0
        print(f"Device: {device.get('name', '?')} ({device.get('type', '?')}), {memory / 1024 ** 3:.1f} GB")
    ready = []
    for preset, info in PRESETS.items():
        found, missing = find_files(server, preset)
        print(f"\n{preset}  [{info['kind']}]  {info['label']}  ({info['license']})")
        for folder, name, url in info["files"]:
            if (folder, name, url) in missing:
                print(f"  MISSING models/{folder}/{name}\n          {url}")
            else:
                print(f"  ok      models/{folder}/{found[folder]}")
        if not missing:
            ready.append(preset)
    print("\nReady: " + (", ".join(ready) if ready else "nothing yet"))
    return 0 if ready else 2


def command_workflow(args):
    """Print the API-format graph, for inspection or other tools."""
    files = {folder: name for folder, name, _ in PRESETS[args.preset]["files"]}
    params = {"prompt": args.prompt, "width": 1024, "height": 1024, "count": 1, "seed": args.seed,
              "seconds": 30, "lyrics": "[instrumental]", "bpm": 100, "key": "C major", "language": "en",
              "timesignature": "4"}
    print(json.dumps(GRAPHS[args.preset](files, params), indent=2))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    def common(command, out=True):
        command.add_argument("--url", help="ComfyUI address (default: COMFY_URL, then ports 8188 and 8000)")
        if out:
            command.add_argument("prompt", help="what to generate")
            command.add_argument("--out", required=True, help="output file")
            command.add_argument("--seed", type=int, default=None, help="default: random, printed")
            command.add_argument("--overwrite", action="store_true", help="replace existing files")
            command.add_argument("--timeout", type=int, default=1800, help="seconds to wait (default 1800)")

    common(sub.add_parser("check", help="show the server, its device and which models are installed"), out=False)

    image = sub.add_parser("image", help="generate PNG images or textures")
    common(image)
    image.add_argument("--preset", choices=[p for p, i in PRESETS.items() if i["kind"] == "image"],
                       default="flux2-klein")
    image.add_argument("--width", type=int, default=1024)
    image.add_argument("--height", type=int, default=1024)
    image.add_argument("--count", type=int, default=1, help="variations in one batch")
    image.add_argument("--tileable", action="store_true", help="make the result repeat without seams")
    image.add_argument("--pbr", action="store_true", help="tileable albedo plus estimated normal, ORM and height")
    image.add_argument("--directx", action="store_true", help="flip the normal green channel (Unreal)")

    music = sub.add_parser("music", help="generate music with ACE-Step")
    common(music)
    music.add_argument("--seconds", type=int, default=60)
    music.add_argument("--lyrics", help="lyrics text or @file; default is instrumental")
    music.add_argument("--bpm", type=int, default=100)
    music.add_argument("--key", choices=KEYS, default="C major", metavar="'C major'")
    music.add_argument("--language", default="en", help="lyrics language code, for example de")
    music.add_argument("--timesignature", choices=["2", "3", "4", "6"], default="4")

    sfx = sub.add_parser("sfx", help="generate a sound effect with Stable Audio 3")
    common(sfx)
    sfx.add_argument("--seconds", type=int, default=5)

    workflow = sub.add_parser("workflow", help="print the workflow graph of a preset")
    workflow.add_argument("preset", choices=sorted(PRESETS))
    workflow.add_argument("prompt")
    workflow.add_argument("--seed", type=int, default=1)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if getattr(args, "seed", 0) is None:
        args.seed = secrets.randbelow(2 ** 32)
    try:
        if args.command == "check":
            return command_check(args)
        if args.command == "workflow":
            return command_workflow(args)
        preset = {"image": getattr(args, "preset", None), "music": "ace-step", "sfx": "sa3-sfx"}[args.command]
        info = PRESETS[preset]
        print(f"Generating with {info['label']}, seed {args.seed}...", flush=True)
        written, notes = command_image(args) if args.command == "image" else command_audio(args, preset)
        record(written, f"ai: {info['label']} (local ComfyUI)", notes,
               license_name=f"AI output; model license: {info['license'].split(':')[0]}")
        for path in written:
            print("Wrote " + path)
        return 0
    except SetupError as error:
        print(error, file=sys.stderr)
        return 2
    except GenerationError as error:
        print(error, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        return 1
    except (OSError, urllib.error.URLError) as error:
        print(f"Lost the connection to ComfyUI or could not write a file: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to a legacy code page
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
