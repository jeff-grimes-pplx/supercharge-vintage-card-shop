#!/usr/bin/env python3
import json
import os
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

VIDEO_DIR = "/home/user/workspace/supercharge-card-shop/video"
FINAL_MP4 = "/home/user/workspace/supercharge-card-shop/supercharge_vintage_card_shop_showcase.mp4"
QA_DIR = os.path.join(VIDEO_DIR, "qa_frames")
os.makedirs(QA_DIR, exist_ok=True)

PALETTE = {
    "sky":     {"bg": (224, 242, 254), "text": (3, 105, 161),  "border": (186, 230, 253)},
    "emerald": {"bg": (209, 250, 229), "text": (4, 120, 87),   "border": (167, 243, 208)},
    "amber":   {"bg": (254, 243, 199), "text": (180, 83, 9),   "border": (253, 230, 138)},
    "rose":    {"bg": (255, 228, 230), "text": (190, 18, 60),  "border": (254, 205, 211)},
}

CAPTION_SPECS = {
    "s01": [
        [("Perplexity Computer connects to", None), ("72 specialized skills, plugins, and live data feeds,", "sky")],
        [("so we built an interactive", None), ("3D Vintage Card Shop", "amber"), ("to explore them all.", None)],
    ],
    "s02": [
        [("Step up to a", None), ("brass and mahogany counter", "amber"), ("stocked with", None), ("6 collectible 1st-Edition booster packs", "emerald")],
        [("organized across finance, cinema, design, engineering, legal, and autonomy.", None)],
    ],
    "s03": [
        [("Slice across the", None), ("top foil crimp seam", "rose"), ("to peel the wrapper back in", None), ("Three.js WebGL2", "sky")],
        [("and fan out", None), ("5 holographic cards", "emerald"), ("from the Wall Street & Alpha series.", None)],
    ],
    "s04": [
        [("Every card runs a", None), ("custom GLSL diffraction shader", "sky"), ("that shifts", None), ("rainbow specular bands", "rose")],
        [("and", None), ("cosmos foil starfields", "amber"), ("across the oil-painted artwork as you tilt your cursor.", None)],
    ],
    "s05": [
        [("Clicking any card opens the", None), ("3D Holographic Inspector", "emerald"), ("with its canonical", None), ("load_skill command,", "sky")],
        [("verified trigger phrases, and a", None), ("flagship prompt", "amber"), ("ready for Perplexity Computer.", None)],
    ],
    "s06": [
        [("Flip the card 180 degrees to inspect its", None), ("1st-Edition Astrolabe backplate,", "amber")],
        [("or click straight through to the", None), ("live Skill and Connector pages", "sky"), ("on Perplexity.", None)],
    ],
    "s07": [
        [("Ripping the", None), ("Auteur & 3D Studio Pack", "rose"), ("pulls", None), ("Lemo-Opuscar code cinema,", "amber")],
        [("1080p30 science documentaries,", "emerald"), ("ElevenLabs voice synthesis, and the", None), ("Brickify 3D LEGO compiler.", "sky")],
    ],
    "s08": [
        [("The", None), ("Design Craft & Web Atelier Pack", "sky"), ("pairs full-stack web apps and", None), ("scroll-story landing pages", "amber")],
        [("with", None), ("Taste-Skill art direction,", "rose"), ("Figma graph connectors, and", None), ("Impeccable frontend QA.", "emerald")],
    ],
    "s09": [
        [("For engineers, the", None), ("Systems, Silicon & Red-Team Pack", "emerald"), ("bundles", None), ("security code audits,", "rose")],
        [("Graphify knowledge graphs,", "sky"), ("Datadog telemetry, and", None), ("autonomous PR shipping.", "amber")],
    ],
    "s10": [
        [("The", None), ("Deal Desk & Core Superpowers Packs", "amber"), ("cover", None), ("contract playbook redlining,", "rose")],
        [("supplier risk concentration scans,", "emerald"), ("Snowflake SQL, and", None), ("live browser & Mac control.", "sky")],
    ],
    "s11": [
        [("Room 02 opens the", None), ("Illuminated Glass Display Cases,", "amber"), ("letting you inspect flagship cards", None)],
        [("shelf by shelf under", None), ("warm tungsten cabinet lights", "rose"), ("with real-time 3D perspective tilt.", None)],
    ],
    "s12": [
        [("Filter the display cabinets by foil tier to isolate", None), ("10 Mythic Holo Plugin Bundles", "rose")],
        [("or", None), ("17 1st-Edition Gold Connectors", "amber"), ("from FactSet, Daloopa, Carbon Arc, and Plaid.", None)],
    ],
    "s13": [
        [("Room 03 houses the", None), ("72-Card Collector Binder", "emerald"), ("spanning global, org, user, and project scopes,", None)],
        [("verified with", None), ("zero schema errors", "sky"), ("and one-click", None), ("JSON and CSV catalog exports.", "amber")],
    ],
    "s14": [
        [("Instant", None), ("full-text search and type filters", "sky"), ("narrow across", None), ("45 Skills, 10 Plugins, and 17 Connectors", "emerald")],
        [("by trigger phrase or publisher and route directly to", None), ("live Perplexity install pages.", "amber")],
    ],
    "s15": [
        [("Room 04 features the", None), ("6-Card Loadout Deck Builder", "rose"), ("with curated presets like", None), ("Wall Street Deal Team", "amber")],
        [("and", None), ("Auteur Design & Video Studio", "sky"), ("plus live Alpha, Depth, and Velocity synergy scoring.", None)],
    ],
    "s16": [
        [("It synthesizes a", None), ("chained multi-skill master prompt", "emerald"), ("ready to paste into", None), ("Perplexity Computer.", "sky")],
        [("Explore all", None), ("6 booster packs and 72 verified cards", "amber"), ("live in the 3D Emporium now.", None)],
    ],
}


def render_bottom_white_caption_bar(lines_spec, font):
    W2, H2 = 3840, 292
    img = Image.new("RGB", (W2, H2), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    seg_w = W2 // 4
    draw.rectangle([0, 0, seg_w, 6], fill=(37, 99, 235))
    draw.rectangle([seg_w, 0, seg_w * 2, 6], fill=(16, 185, 129))
    draw.rectangle([seg_w * 2, 0, seg_w * 3, 6], fill=(245, 158, 11))
    draw.rectangle([seg_w * 3, 0, W2, 6], fill=(225, 29, 72))
    draw.line([(0, 7), (W2, 7)], fill=(226, 232, 240), width=2)
    line_ys = [64, 168] if len(lines_spec) == 2 else [116]
    space_w = draw.textlength(" ", font=font)
    for line_idx, tokens in enumerate(lines_spec):
        y = line_ys[line_idx]
        widths = [draw.textlength(t, font=font) for t, _ in tokens]
        total_w = sum(widths) + space_w * (len(tokens) - 1)
        cur_x = (W2 - total_w) / 2.0
        x_ptr = cur_x
        for (txt, color_key), w in zip(tokens, widths):
            if color_key and color_key in PALETTE:
                pal = PALETTE[color_key]
                bbox = draw.textbbox((x_ptr, y), txt, font=font)
                draw.rounded_rectangle(
                    [bbox[0] - 16, y - 4, bbox[2] + 16, y + 78],
                    radius=18,
                    fill=pal["bg"],
                    outline=pal["border"],
                    width=2,
                )
            x_ptr += w + space_w
        x_ptr = cur_x
        for (txt, color_key), w in zip(tokens, widths):
            fill_col = (
                PALETTE[color_key]["text"]
                if (color_key and color_key in PALETTE)
                else (15, 23, 42)
            )
            draw.text((x_ptr, y), txt, font=font, fill=fill_col)
            x_ptr += w + space_w
    return cv2.cvtColor(
        np.array(img.resize((1920, 146), Image.Resampling.LANCZOS)),
        cv2.COLOR_RGB2BGR,
    )


def main():
    raw_webm_file = open(os.path.join(VIDEO_DIR, "latest_raw_webm.txt")).read().strip()
    print("Inspecting raw 1920x934 WebM:", raw_webm_file)

    manifest = json.load(open(os.path.join(VIDEO_DIR, "scenes.json")))
    scenes = manifest["scenes"]
    total_dur = manifest["total_duration"]

    # Pre-render all 16 2x-Retina bottom white caption bars
    font_path = os.path.join(VIDEO_DIR, "InterVariable.ttf")
    font = ImageFont.truetype(font_path, 60)
    font.set_variation_by_axes([32, 700])

    caption_bars = {}
    for sc in scenes:
        sid = sc["id"]
        caption_bars[sid] = render_bottom_white_caption_bar(CAPTION_SPECS[sid], font)
    print(f"Pre-rendered {len(caption_bars)} 2x-Retina bottom white caption bars.")

    # Detect exact frame where #FF00FF warmup curtain disappears (after appearing)
    cap = cv2.VideoCapture(raw_webm_file)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    frame_idx = 0
    seen_curtain = False
    t_trim = 0.0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        patch = frame[400:500, 900:1020]
        b, g, r = patch.mean(axis=(0, 1))
        is_magenta = r > 200 and b > 200 and g < 50
        if is_magenta:
            seen_curtain = True
        elif seen_curtain:
            t_trim = frame_idx / fps
            break
        frame_idx += 1
    cap.release()
    t_trim = round(t_trim + 0.04, 3)
    print(f"Detected warmup curtain removal at t_trim = {t_trim:.3f}s")

    master_wav = os.path.join(VIDEO_DIR, "master_audio.wav")
    total_frames = int(round(total_dur * 30.0))
    W, VP_H, CAP_H, FULL_H = 1920, 934, 146, 1080

    # Precompute 6px upward drop shadow multipliers for y = 928..934
    shadow_mult = np.linspace(0.92, 0.58, 6, dtype=np.float32).reshape(6, 1, 1)

    # Start FFmpeg reader decoding raw 1920x934 BGR24 frames at locked 30.0 fps CFR
    reader_cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-ss",
        str(t_trim),
        "-i",
        raw_webm_file,
        "-r",
        "30",
        "-vsync",
        "cfr",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-",
    ]
    reader = subprocess.Popen(reader_cmd, stdout=subprocess.PIPE, bufsize=W * VP_H * 3 * 4)

    # Start FFmpeg writer encoding 1920x1080 30fps CFR H.264 CRF 13 + 192k stereo AAC
    writer_cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-s",
        f"{W}x{FULL_H}",
        "-pix_fmt",
        "bgr24",
        "-r",
        "30",
        "-i",
        "-",
        "-i",
        master_wav,
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-r",
        "30",
        "-vsync",
        "cfr",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "13",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-t",
        f"{total_dur:.3f}",
        "-movflags",
        "+faststart",
        FINAL_MP4,
    ]
    writer = subprocess.Popen(writer_cmd, stdin=subprocess.PIPE)

    frame_bytes = W * VP_H * 3
    last_vp = np.zeros((VP_H, W, 3), dtype=np.uint8)
    out_frame = np.empty((FULL_H, W, 3), dtype=np.uint8)

    # Map scene boundaries in frames (30 fps)
    scene_ranges = []
    for idx, sc in enumerate(scenes):
        f_start = int(round(sc["start_time"] * 30.0))
        f_end = int(round(sc["end_time"] * 30.0))
        scene_ranges.append((idx, sc["id"], f_start, f_end))

    print(f"Compositing {total_frames} frames at 1920x1080 (1:1 unsharp viewport + 2x-Retina white caption bar)...")
    for f_idx in range(total_frames):
        raw = reader.stdout.read(frame_bytes)
        if len(raw) == frame_bytes:
            vp = np.frombuffer(raw, dtype=np.uint8).reshape((VP_H, W, 3))
            last_vp = vp
        else:
            vp = last_vp

        # 1. Crisp 1:1 unsharp mask on top viewport (y = 0..934)
        blur = cv2.GaussianBlur(vp, (0, 0), 0.85)
        sharp_vp = cv2.addWeighted(vp, 1.48, blur, -0.48, 0)

        # 2. Subtle 6px upward drop shadow at y = 928..934
        sharp_vp[928:934] = (sharp_vp[928:934].astype(np.float32) * shadow_mult).astype(np.uint8)
        out_frame[0:VP_H] = sharp_vp

        # 3. Determine active caption bar + 9-frame cross-dissolve at scene transitions
        cur_sc_idx = len(scene_ranges) - 1
        for idx, sid, f_start, f_end in scene_ranges:
            if f_start <= f_idx < f_end:
                cur_sc_idx = idx
                break
        _, cur_sid, cur_start, cur_end = scene_ranges[cur_sc_idx]
        cap_bar = caption_bars[cur_sid].copy()

        # Cross-dissolve over first 9 frames of a new scene
        if cur_sc_idx > 0 and (f_idx - cur_start) < 9:
            prev_sid = scene_ranges[cur_sc_idx - 1][1]
            alpha = (f_idx - cur_start + 1) / 10.0
            cap_bar = cv2.addWeighted(caption_bars[prev_sid], 1.0 - alpha, cap_bar, alpha, 0)

        # 4. Smooth continuous progress bar across y = 934..938 (rows 0..4 of cap_bar) in #1D4ED8 (BGR: 216, 78, 29)
        prog_w = max(1, min(W, int(round(W * ((f_idx + 1) / float(total_frames))))))
        cap_bar[0:4, 0:prog_w] = (216, 78, 29)

        out_frame[VP_H:FULL_H] = cap_bar
        writer.stdin.write(out_frame.tobytes())

    writer.stdin.close()
    reader.stdout.close()
    reader.wait()
    writer.wait()

    # Verify with ffprobe
    probe = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,size:stream=codec_name,width,height,r_frame_rate",
            "-of",
            "json",
            FINAL_MP4,
        ],
        text=True,
    )
    print("FFprobe verification:", probe)

    # Extract 16 high-res PNG QA frames at the midpoint of each scene
    for idx, sc in enumerate(scenes):
        mid_t = 0.5 * (sc["start_time"] + sc["end_time"])
        out_png = os.path.join(QA_DIR, f"scene_{idx+1:02d}_{sc['id']}.png")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-ss",
                f"{mid_t:.2f}",
                "-i",
                FINAL_MP4,
                "-frames:v",
                "1",
                out_png,
            ],
            check=True,
        )
    print(f"Extracted 16 PNG QA frames to {QA_DIR}")


if __name__ == "__main__":
    main()
