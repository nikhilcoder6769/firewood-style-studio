#!/usr/bin/env python3
"""
Lightweight audio processor & beat/drop detector (FFmpeg + NumPy only).
No librosa/scipy needed on phone!

Subcommands:
  slowed-reverb  Create phonk/cinematic slowed + reverb + optional bass boost master
  detect-beats   Detect BPM, beat timestamps, and the main drop timestamp (outputs JSON)
"""

from __future__ import annotations
import argparse
import json
import subprocess
from pathlib import Path
import numpy as np


def slowed_reverb(
    src: Path,
    dst: Path,
    speed: float = 0.85,
    bass_db: float = 4.0,
    reverb_mix: float = 0.35,
    loudnorm: bool = True,
) -> None:
    """Apply vinyl-style pitch+speed slow, stereo reverb (aecho), bass boost & loudness norm."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    sr = 44100
    # Lower pitch and tempo together cleanly via asetrate + aresample
    new_sr = int(sr * speed)
    filters = [
        f"aresample={sr}",
        f"asetrate={new_sr}",
        f"aresample={sr}",
    ]
    if bass_db != 0.0:
        filters.append(f"bass=g={bass_db:.1f}:f=95:w=0.6")
    # Lush atmospheric hall-like reverb tail via layered aecho
    d1, d2 = 55, 118
    c1 = round(reverb_mix * 0.65, 3)
    c2 = round(reverb_mix * 0.45, 3)
    filters.append(f"aecho=0.82:0.78:{d1}|{d2}:{c1}|{c2}")
    if loudnorm:
        filters.append("alimiter=limit=0.95:attack=4:release=40")

    cmd = [
        "ffmpeg", "-y", "-v", "error", "-i", str(src),
        "-vn", "-af", ",".join(filters),
        "-ar", str(sr), "-ac", "2",
        str(dst),
    ]
    subprocess.run(cmd, check=True)
    print(f"Saved slowed+reverb audio -> {dst}")


def detect_beats(src: Path, out_json: Path | None = None, min_gap_s: float = 0.34) -> dict:
    """Fast onset-flux beat & drop detector using FFmpeg mono PCM + NumPy."""
    sr = 16000
    hop = 256  # 16ms per frame
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(src),
        "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"
    ])
    audio = np.frombuffer(raw, dtype=np.float32)
    dur = len(audio) / sr
    if dur < 1.0:
        raise ValueError("Audio too short (<1s)")

    # Low-band emphasis (~kick/bass energy via simple moving-average lowpass proxy)
    n_frames = len(audio) // hop
    frames = audio[: n_frames * hop].reshape(n_frames, hop)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-10)
    # Positive energy flux (onset strength)
    flux = np.maximum(0.0, np.diff(rms, prepend=rms[0]))
    # Adaptive threshold via local rolling mean
    win = max(5, int(0.8 * sr / hop))
    kernel = np.ones(win) / win
    local_mean = np.convolve(flux, kernel, mode="same")
    thresh = local_mean * 1.85 + np.percentile(flux, 75) * 0.45

    peaks = []
    min_gap_frames = int(min_gap_s * sr / hop)
    last = -min_gap_frames
    for i in range(2, n_frames - 2):
        if i - last < min_gap_frames:
            continue
        if flux[i] > thresh[i] and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]:
            peaks.append(i)
            last = i

    beats = [round(p * hop / sr, 3) for p in peaks]

    # Estimate BPM from median inter-beat interval
    bpm = 120.0
    if len(beats) > 3:
        ibis = np.diff(beats)
        med = float(np.median(ibis))
        while med > 0.85:
            med /= 2.0
        while 0.0 < med < 0.32:
            med *= 2.0
        if med > 0:
            bpm = round(60.0 / med, 1)

    # Detect main drop: largest jump in 2-second rolling RMS window
    w2 = max(10, int(2.0 * sr / hop))
    roll_rms = np.convolve(rms, np.ones(w2) / w2, mode="same")
    jump = roll_rms[w2:] - roll_rms[:-w2]
    drop_idx = int(np.argmax(jump)) + w2 // 2 if len(jump) else 0
    drop_s = round(drop_idx * hop / sr, 3)

    # Snap drop to nearest detected beat if close
    if beats:
        nearest = min(beats, key=lambda b: abs(b - drop_s))
        if abs(nearest - drop_s) < 0.7:
            drop_s = nearest

    result = {
        "source": str(src),
        "duration_s": round(dur, 3),
        "estimated_bpm": bpm,
        "drop_time_s": drop_s,
        "beat_count": len(beats),
        "beats_s": beats,
    }
    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"Saved beat map ({len(beats)} beats, ~{bpm} BPM, drop@{drop_s}s) -> {out_json}")
    else:
        print(json.dumps(result, indent=2))
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description="FireWood Studio Lightweight Audio Tools")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("slowed-reverb", help="Make slowed + reverb + bass boost audio")
    p1.add_argument("input", type=Path)
    p1.add_argument("output", type=Path)
    p1.add_argument("--speed", type=float, default=0.85, help="Playback speed/pitch ratio (default 0.85)")
    p1.add_argument("--bass", type=float, default=4.0, help="Bass boost dB (default 4.0)")
    p1.add_argument("--reverb", type=float, default=0.35, help="Reverb mix 0..1 (default 0.35)")

    p2 = sub.add_parser("detect-beats", help="Detect BPM, beats, and main drop timestamp")
    p2.add_argument("input", type=Path)
    p2.add_argument("--out", type=Path, default=None, help="Output JSON path")
    p2.add_argument("--min-gap", type=float, default=0.34, help="Min seconds between beats")

    args = ap.parse_args()
    if args.cmd == "slowed-reverb":
        slowed_reverb(args.input, args.output, speed=args.speed, bass_db=args.bass, reverb_mix=args.reverb)
    elif args.cmd == "detect-beats":
        detect_beats(args.input, out_json=args.out, min_gap_s=args.min_gap)


if __name__ == "__main__":
    main()
