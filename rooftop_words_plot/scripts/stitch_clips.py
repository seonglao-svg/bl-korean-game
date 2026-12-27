#!/usr/bin/env python3
"""
Automated Colour-Matching Video Stitcher for Rooftop Words (옥탑방의 말)
========================================================================
Stitches consecutive 6–8s AI-generated video clips (Flow / Veo / Kling / Runway)
into a single seamless, colour-locked, web/mobile-ready 9:16 MP4.

How it fixes the AI "colour pop" at clip seams:
  1. Averages the final 3 frames of Clip N (the already-matched stream) and the
     first 3 frames of Clip N+1 to eliminate single-frame grain noise.
  2. Builds a smoothed, monotonic per-channel (R/G/B) CDF quantile tone-curve
     baked into a 17x17x17 .cube 3D LUT (applied via ffmpeg `lut3d`), aligning
     exposure, contrast, shadow lift, and warm/cool white balance simultaneously.
  3. Blends the seam with a short visual cross-dissolve (`xfade`, default 0.18s)
     and audio crossfade (`acrossfade`, default 0.06s), automatically inserting
     silence if any clip has no audio track (e.g., a silent 1C idle loop).
  4. Normalises resolution, framerate, SAR, and pixel format (`yuv420p`) and
     outputs fast-start H.264/AAC MP4 ready for web or Capacitor mobile apps.

Requirements:
  - Python 3.9+
  - Pillow (`pip install pillow`)
  - ffmpeg & ffprobe on PATH

Examples:
  # 1. Stitch a single multi-part scene
  python3 rooftop_words_plot/scripts/stitch_clips.py part1.mp4 part2.mp4 -o act1_b02_minjun.mp4

  # 2. Stitch 3 clips with a custom 0.25s cross-dissolve and debug seam image
  python3 rooftop_words_plot/scripts/stitch_clips.py a.mp4 b.mp4 c.mp4 -o out.mp4 --fade 0.25 --debug-seam seam.jpg

  # 3. Batch-stitch an entire folder (groups *_part1/_part2, *_1/_2, *_p1/_p2)
  python3 rooftop_words_plot/scripts/stitch_clips.py --batch ./raw_clips --out-dir ./stitched_clips
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    from PIL import Image
except ImportError:
    print("ERROR: Pillow is required. Install with: pip install pillow", file=sys.stderr)
    sys.exit(1)


# ---------------------------------------------------------------------------
# FFprobe / FFmpeg inspection helpers
# ---------------------------------------------------------------------------

def require_ffmpeg() -> None:
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            print(f"ERROR: `{tool}` not found on PATH. Please install FFmpeg first.", file=sys.stderr)
            sys.exit(1)


def probe_video(path: Path) -> Dict:
    cmd = [
        "ffprobe",
        "-v", "error",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v_stream:
        raise ValueError(f"No video stream found in {path}")

    # Parse framerate safely (e.g. "24/1" or "24000/1001")
    fps_str = v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "24/1"
    if "/" in fps_str:
        num, den = fps_str.split("/", 1)
        fps = float(num) / float(den) if float(den) else 24.0
    else:
        fps = float(fps_str)
    if fps <= 1.0 or fps > 120.0:
        fps = 24.0

    dur = float(v_stream.get("duration") or data.get("format", {}).get("duration") or 0.0)
    return {
        "path": path,
        "width": int(v_stream["width"]),
        "height": int(v_stream["height"]),
        "fps": fps,
        "duration": dur,
        "has_audio": a_stream is not None,
    }


def extract_boundary_frames(
    video_path: Path,
    where: str,
    duration: float,
    tmp_dir: Path,
    tag: str,
    count: int = 3,
    extra_vf: Optional[str] = None,
) -> List[Image.Image]:
    """Extract `count` frames near start or end of a video and return RGB PIL Images."""
    out_pattern = tmp_dir / f"{tag}_{where}_%02d.png"
    vf_parts = []
    if extra_vf:
        vf_parts.append(extra_vf)
    # Downscale analysis frames to max 360px wide for fast, low-noise histogram matching
    vf_parts.append("scale='min(360,iw)':-2")
    vf = ",".join(vf_parts)

    if where == "start":
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(video_path),
            "-vf", vf,
            "-frames:v", str(count),
            str(out_pattern),
        ]
    else:
        # Seek close to tail (0.35s before end) and take the last `count` frames
        seek_pos = max(0.0, duration - 0.45)
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{seek_pos:.3f}",
            "-i", str(video_path),
            "-vf", vf,
            str(out_pattern),
        ]

    subprocess.run(cmd, check=True)
    files = sorted(tmp_dir.glob(f"{tag}_{where}_*.png"))
    if not files:
        raise RuntimeError(f"Failed to extract {where} frames from {video_path}")
    chosen = files[:count] if where == "start" else files[-count:]
    imgs = []
    for f in chosen:
        with Image.open(f) as im:
            imgs.append(im.convert("RGB"))
    return imgs


# ---------------------------------------------------------------------------
# Smooth Quantile Histogram Colour-Transfer LUT (17x17x17 .cube)
# ---------------------------------------------------------------------------

def _combined_channel_histograms(images: List[Image.Image]) -> Tuple[List[int], List[int], List[int]]:
    hr = [0] * 256
    hg = [0] * 256
    hb = [0] * 256
    for im in images:
        h = im.histogram()  # 768 ints: 256 R, 256 G, 256 B
        for i in range(256):
            hr[i] += h[i]
            hg[i] += h[256 + i]
            hb[i] += h[512 + i]
    return hr, hg, hb


def _cdf(hist: List[int]) -> List[float]:
    total = float(sum(hist))
    if total <= 0:
        return [i / 255.0 for i in range(256)]
    acc = 0.0
    out = []
    for v in hist:
        acc += v
        out.append(acc / total)
    return out


def _build_channel_lut(src_hist: List[int], ref_hist: List[int], strength: float) -> List[float]:
    """
    Build a smooth, monotonic 256-entry transfer curve mapping `src` -> `ref`
    in [0.0, 1.0], damped by `strength` and gently smoothed to prevent banding.
    """
    src_cdf = _cdf(src_hist)
    ref_cdf = _cdf(ref_hist)

    # Exact quantile mapping via two-pointer walk
    raw_map = [0.0] * 256
    j = 0
    for i in range(256):
        p = src_cdf[i]
        while j < 255 and ref_cdf[j] < p:
            j += 1
        # Linear interpolation between j-1 and j for smoother gradients
        if j > 0 and ref_cdf[j] > ref_cdf[j - 1]:
            t = (p - ref_cdf[j - 1]) / (ref_cdf[j] - ref_cdf[j - 1])
            mapped = (j - 1) + max(0.0, min(1.0, t))
        else:
            mapped = float(j)
        # Blend with identity according to strength, and limit extreme wild jumps (>48/255)
        delta = max(-48.0, min(48.0, mapped - i))
        raw_map[i] = max(0.0, min(255.0, i + delta * strength))

    # 3-pass gentle box smoothing (radius 3) so skin tones never band
    smooth = raw_map[:]
    for _ in range(3):
        nxt = [0.0] * 256
        for i in range(256):
            lo = max(0, i - 3)
            hi = min(255, i + 3)
            nxt[i] = sum(smooth[lo : hi + 1]) / float(hi - lo + 1)
        smooth = nxt

    # Enforce monotonicity & normalise to [0.0, 1.0]
    out = [0.0] * 256
    prev = 0.0
    for i in range(256):
        val = max(prev, min(255.0, smooth[i]))
        prev = val
        out[i] = val / 255.0
    return out


def write_match_cube_lut(
    src_imgs: List[Image.Image],
    ref_imgs: List[Image.Image],
    cube_path: Path,
    strength: float = 0.90,
    size: int = 17,
) -> Tuple[float, float, float]:
    """
    Generate a 17x17x17 .cube 3D LUT matching `src_imgs` to `ref_imgs`.
    Returns average RGB delta (dR, dG, dB) in 0..255 for logging.
    """
    sr, sg, sb = _combined_channel_histograms(src_imgs)
    rr, rg, rb = _combined_channel_histograms(ref_imgs)

    lut_r = _build_channel_lut(sr, rr, strength)
    lut_g = _build_channel_lut(sg, rg, strength)
    lut_b = _build_channel_lut(sb, rb, strength)

    # Mean channel shift summary
    def mean_of(h: List[int]) -> float:
        tot = sum(h)
        return sum(i * c for i, c in enumerate(h)) / tot if tot else 0.0

    deltas = (mean_of(rr) - mean_of(sr), mean_of(rg) - mean_of(sg), mean_of(rb) - mean_of(sb))

    # .cube standard order: R changes fastest, then G, then B
    lines = [
        "TITLE \"RooftopWords Seam Colour Match\"",
        f"LUT_3D_SIZE {size}",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
    ]
    denom = float(size - 1)
    for bi in range(size):
        b_idx = int(round((bi / denom) * 255))
        bv = lut_b[b_idx]
        for gi in range(size):
            g_idx = int(round((gi / denom) * 255))
            gv = lut_g[g_idx]
            for ri in range(size):
                r_idx = int(round((ri / denom) * 255))
                rv = lut_r[r_idx]
                lines.append(f"{rv:.6f} {gv:.6f} {bv:.6f}")

    cube_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return deltas


def escape_ffmpeg_path(p: Path) -> str:
    """Escape a path for FFmpeg filtergraph single-quoted value."""
    s = str(p.resolve()).replace("\\", "/")
    s = s.replace(":", r"\:").replace("'", r"\'")
    return s


# ---------------------------------------------------------------------------
# Core Stitching Engine
# ---------------------------------------------------------------------------

def stitch_clips(
    clips: List[Path],
    output: Path,
    fade: float = 0.18,
    audio_fade: float = 0.06,
    strength: float = 0.90,
    crf: int = 21,
    grain: int = 0,
    debug_seam: Optional[Path] = None,
) -> None:
    if len(clips) < 2:
        raise ValueError("Please provide at least 2 clips to stitch.")

    metas = [probe_video(c) for c in clips]
    target_w = metas[0]["width"]
    target_h = metas[0]["height"]
    target_fps = metas[0]["fps"]

    # Ensure fade never exceeds 35% of the shortest clip
    min_dur = min(m["duration"] for m in metas)
    eff_fade = min(fade, max(0.0, min_dur * 0.35))
    eff_afade = min(audio_fade, eff_fade) if eff_fade > 0 else 0.0

    print(
        f"Stitching {len(clips)} clips -> {output.name} "
        f"({target_w}x{target_h} @ {target_fps:.2f}fps, xfade={eff_fade:.2f}s, strength={strength:.2f})"
    )

    with tempfile.TemporaryDirectory(prefix="rooftop_stitch_") as tmp:
        tmp_dir = Path(tmp)
        lut_paths: List[Optional[Path]] = [None] * len(clips)

        # Chain-match Clip i to the colour-corrected tail of Clip i-1!
        prev_tail_imgs = extract_boundary_frames(
            clips[0], "end", metas[0]["duration"], tmp_dir, "clip0"
        )

        debug_panels: List[Tuple[Image.Image, Image.Image, Image.Image]] = []

        for idx in range(1, len(clips)):
            cur_head_raw = extract_boundary_frames(
                clips[idx], "start", metas[idx]["duration"], tmp_dir, f"clip{idx}_raw"
            )
            cube_file = tmp_dir / f"match_{idx}.cube"
            dr, dg, db = write_match_cube_lut(
                cur_head_raw, prev_tail_imgs, cube_file, strength=strength
            )
            lut_paths[idx] = cube_file
            print(
                f"  Seam {idx}: {clips[idx - 1].name} -> {clips[idx].name} | "
                f"tone shift corrected (dR={dr:+.1f}, dG={dg:+.1f}, dB={db:+.1f})"
            )

            lut_vf = f"lut3d=file='{escape_ffmpeg_path(cube_file)}'"
            if debug_seam is not None:
                matched_head = extract_boundary_frames(
                    clips[idx], "start", metas[idx]["duration"], tmp_dir,
                    f"clip{idx}_matched", count=1, extra_vf=lut_vf,
                )
                debug_panels.append((prev_tail_imgs[-1], cur_head_raw[0], matched_head[0]))

            # Extract the colour-matched tail of Clip idx as reference for Clip idx+1
            if idx < len(clips) - 1:
                prev_tail_imgs = extract_boundary_frames(
                    clips[idx], "end", metas[idx]["duration"], tmp_dir,
                    f"clip{idx}_end", extra_vf=lut_vf,
                )

        # Save optional before/after comparison strip (Ref Tail | Raw Next | Colour-Matched Next)
        if debug_seam is not None and debug_panels:
            pw, ph = debug_panels[0][0].size
            strip = Image.new("RGB", (pw * 3, ph * len(debug_panels)))
            for row, (ref_im, raw_im, fix_im) in enumerate(debug_panels):
                strip.paste(ref_im.resize((pw, ph)), (0, row * ph))
                strip.paste(raw_im.resize((pw, ph)), (pw, row * ph))
                strip.paste(fix_im.resize((pw, ph)), (pw * 2, row * ph))
            debug_seam.parent.mkdir(parents=True, exist_ok=True)
            strip.save(debug_seam, quality=92)
            print(f"  Saved seam comparison strip -> {debug_seam} (Left: Clip A end | Mid: Raw Clip B | Right: Matched Clip B)")

        # Build unified FFmpeg filtergraph
        cmd = ["ffmpeg", "-y", "-v", "error"]
        for c in clips:
            cmd.extend(["-i", str(c)])

        filter_lines: List[str] = []
        v_labels: List[str] = []
        a_labels: List[str] = []

        for idx, meta in enumerate(metas):
            v_chain = [
                f"fps={target_fps:.6f}",
                f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease",
                f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2",
                "setsar=1",
                "format=yuv420p",
            ]
            if lut_paths[idx] is not None:
                v_chain.append(f"lut3d=file='{escape_ffmpeg_path(lut_paths[idx])}'")
            v_chain.append("setpts=PTS-STARTPTS")
            v_lbl = f"v{idx}"
            filter_lines.append(f"[{idx}:v]" + ",".join(v_chain) + f"[{v_lbl}]")
            v_labels.append(v_lbl)

            a_lbl = f"a{idx}"
            if meta["has_audio"]:
                filter_lines.append(
                    f"[{idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                    f"asetpts=PTS-STARTPTS[{a_lbl}]"
                )
            else:
                # Auto-generate silent audio track for silent 1C idle clips
                filter_lines.append(
                    f"anullsrc=channel_layout=stereo:sample_rate=48000,"
                    f"atrim=duration={meta['duration']:.6f},asetpts=PTS-STARTPTS[{a_lbl}]"
                )
            a_labels.append(a_lbl)

        # Chain video xfade and audio acrossfade (or concat when fade == 0)
        if eff_fade > 0.0:
            cur_v = v_labels[0]
            cur_a = a_labels[0]
            cum_v_dur = metas[0]["duration"]
            for idx in range(1, len(clips)):
                offset = max(0.0, cum_v_dur - eff_fade)
                out_v = f"xv{idx}"
                filter_lines.append(
                    f"[{cur_v}][{v_labels[idx]}]xfade=transition=fade:"
                    f"duration={eff_fade:.4f}:offset={offset:.4f}[{out_v}]"
                )
                cur_v = out_v
                cum_v_dur = offset + metas[idx]["duration"]

                out_a = f"xa{idx}"
                if eff_afade > 0.0:
                    # Trim audio slightly if video xfade is longer than audio fade to preserve lip-sync!
                    a_trim_diff = eff_fade - eff_afade
                    if a_trim_diff > 0.005:
                        trimmed_a = f"at{idx}"
                        filter_lines.append(
                            f"[{a_labels[idx]}]atrim=start={a_trim_diff:.4f},asetpts=PTS-STARTPTS[{trimmed_a}]"
                        )
                        next_a = trimmed_a
                    else:
                        next_a = a_labels[idx]
                    filter_lines.append(
                        f"[{cur_a}][{next_a}]acrossfade=d={eff_afade:.4f}:c1=tri:c2=tri[{out_a}]"
                    )
                else:
                    filter_lines.append(f"[{cur_a}][{a_labels[idx]}]concat=n=2:v=0:a=1[{out_a}]")
                cur_a = out_a
        else:
            concat_inputs = "".join(f"[{v_labels[i]}][{a_labels[i]}]" for i in range(len(clips)))
            filter_lines.append(f"{concat_inputs}concat=n={len(clips)}:v=1:a=1[vcat][acat]")
            cur_v, cur_a = "vcat", "acat"

        # Optional whisper-light unified film grain across the stitched timeline
        if grain > 0:
            filter_lines.append(f"[{cur_v}]noise=alls={grain}:allf=t+u,format=yuv420p[vfinal]")
            cur_v = "vfinal"
        else:
            filter_lines.append(f"[{cur_v}]format=yuv420p[vfinal]")
            cur_v = "vfinal"

        output.parent.mkdir(parents=True, exist_ok=True)
        cmd.extend([
            "-filter_complex", ";\n".join(filter_lines),
            "-map", f"[{cur_v}]",
            "-map", f"[{cur_a}]",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", str(crf),
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "128k",
            "-movflags", "+faststart",
            str(output),
        ])
        subprocess.run(cmd, check=True)
        out_mb = output.stat().st_size / (1024 * 1024)
        out_meta = probe_video(output)
        print(f"  Done! {output} ({out_meta['duration']:.2f}s, {out_mb:.2f} MB)")


# ---------------------------------------------------------------------------
# Batch Directory Grouping
# ---------------------------------------------------------------------------

PART_PATTERN = re.compile(
    r"^(?P<group>.+?)(?:[_\-.]?(?:part|pt|p|clip|seg)[_\-.]?(?P<num>\d+)|[_\-.](?P<plain_num>\d+))$",
    re.IGNORECASE,
)


def discover_batch_groups(batch_dir: Path) -> Dict[str, List[Path]]:
    groups: Dict[str, List[Tuple[int, Path]]] = {}
    for p in sorted(batch_dir.iterdir()):
        if not p.is_file() or p.suffix.lower() not in {".mp4", ".mov", ".webm", ".mkv"}:
            continue
        m = PART_PATTERN.match(p.stem)
        if not m:
            continue
        group_name = m.group("group").rstrip("_-.")
        part_num = int(m.group("num") or m.group("plain_num"))
        groups.setdefault(group_name, []).append((part_num, p))

    ready: Dict[str, List[Path]] = {}
    for name, items in sorted(groups.items()):
        if len(items) >= 2:
            items.sort(key=lambda t: (t[0], t[1].name))
            ready[name] = [p for _, p in items]
    return ready


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Automated colour-matching video stitcher for AI-generated K-drama FMV clips."
    )
    parser.add_argument("clips", nargs="*", type=Path, help="Ordered list of video clips to stitch.")
    parser.add_argument("-o", "--output", type=Path, help="Output .mp4 path (single mode).")
    parser.add_argument("--batch", type=Path, help="Directory of multi-part clips (*_part1/_part2 or *_1/_2).")
    parser.add_argument("--out-dir", type=Path, help="Output directory for --batch mode.")
    parser.add_argument("--fade", type=float, default=0.18, help="Visual cross-dissolve seconds at seam (default: 0.18).")
    parser.add_argument("--audio-fade", type=float, default=0.06, help="Audio crossfade seconds at seam (default: 0.06).")
    parser.add_argument("--strength", type=float, default=0.90, help="Colour match strength 0.0–1.0 (default: 0.90).")
    parser.add_argument("--crf", type=int, default=21, help="H.264 quality CRF (lower=sharper, default: 21).")
    parser.add_argument("--grain", type=int, default=0, help="Optional subtle unifying film grain 0–8 (default: 0).")
    parser.add_argument("--debug-seam", type=Path, help="Optional path to save before/after seam comparison JPG.")
    parser.add_argument("--dry-run", action="store_true", help="List detected batch groups without encoding.")
    args = parser.parse_args()

    require_ffmpeg()

    if args.batch:
        if not args.batch.is_dir():
            print(f"ERROR: Batch folder not found: {args.batch}", file=sys.stderr)
            return 1
        groups = discover_batch_groups(args.batch)
        if not groups:
            print(
                f"No multi-part clip groups found in {args.batch}. "
                "Name clips like scene_part1.mp4 / scene_part2.mp4 or scene_1.mp4 / scene_2.mp4.",
                file=sys.stderr,
            )
            return 1
        out_dir = args.out_dir or (args.batch / "stitched")
        print(f"Found {len(groups)} scene group(s) in {args.batch}:")
        for gname, gclips in groups.items():
            print(f"  - {gname}.mp4 <- {[c.name for c in gclips]}")
            if not args.dry_run:
                seam_dbg = (out_dir / f"{gname}_seam_debug.jpg") if args.debug_seam else None
                stitch_clips(
                    gclips,
                    out_dir / f"{gname}.mp4",
                    fade=args.fade,
                    audio_fade=args.audio_fade,
                    strength=args.strength,
                    crf=args.crf,
                    grain=args.grain,
                    debug_seam=seam_dbg,
                )
        return 0

    if not args.clips or not args.output:
        parser.print_help()
        return 1

    stitch_clips(
        args.clips,
        args.output,
        fade=args.fade,
        audio_fade=args.audio_fade,
        strength=args.strength,
        crf=args.crf,
        grain=args.grain,
        debug_seam=args.debug_seam,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
