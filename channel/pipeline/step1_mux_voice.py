import argparse
import json
import os
import re
import subprocess
import sys

# ==============================================================
# إعدادات افتراضية (تقدر تعدّلها أو تبعتها من التيرمينال)
# ==============================================================
DEFAULT_SR = 48000
DEFAULT_GAIN = 1.0
DEFAULT_SILENCE_DB = -38.0
DEFAULT_SILENCE_DUR = 0.35


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        print("خطأ في تنفيذ الأمر:\n", " ".join(cmd))
        print(p.stderr)
        sys.exit(p.returncode)
    return p.stdout, p.stderr


def probe(path):
    out, _ = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path])
    return json.loads(out)


def detect_speech_bounds(media_path, total_dur=None, silence_db=DEFAULT_SILENCE_DB, silence_dur=DEFAULT_SILENCE_DUR):
    """يكتشف أول وآخر لحظة كلام في أي ملف صوت أو فيديو فيه صوت."""
    if total_dur is None:
        total_dur = float(probe(media_path)["format"]["duration"])

    _, err = run([
        "ffmpeg", "-i", media_path,
        "-af", f"silencedetect=noise={silence_db}dB:d={silence_dur}",
        "-f", "null", "-",
    ])
    starts = [float(m) for m in re.findall(r"silence_start:\s*(-?[0-9.]+)", err)]
    ends = [float(m) for m in re.findall(r"silence_end:\s*(-?[0-9.]+)", err)]

    speech_start = 0.0
    if starts and starts[0] <= 0.25 and ends:
        speech_start = ends[0]

    speech_end = total_dur
    if starts:
        last_s = starts[-1]
        has_end = len(ends) >= len(starts)
        if not has_end or (total_dur - ends[-1]) <= 0.25:
            if last_s > speech_start + 0.5:
                speech_end = last_s

    return round(speech_start, 2), round(speech_end, 2)


def mux_voice(video_path, audio_path, output_path=None, sr=DEFAULT_SR, gain=DEFAULT_GAIN,
              silence_db=DEFAULT_SILENCE_DB, silence_dur=DEFAULT_SILENCE_DUR):
    """يركّب الصوت على الفيديو الصامت ويحافظ على مدة الفيديو بالظبط."""
    for p in (video_path, audio_path):
        if not os.path.exists(p):
            print("ملف غير موجود:", p)
            sys.exit(1)

    if not output_path:
        stem, ext = os.path.splitext(video_path)
        output_path = f"{stem}_voiced{ext or '.mp4'}"

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    v_dur = float(probe(video_path)["format"]["duration"])
    a_dur = float(probe(audio_path)["format"]["duration"])
    diff = v_dur - a_dur

    if diff < -0.35:
        print(f"⚠️ تنبيه: الصوت أطول من الفيديو بـ {-diff:.2f}s (هيتقص من آخره) -> {os.path.basename(video_path)}")
    elif diff > 1.5:
        print(f"ℹ️ ملاحظة: الفيديو أطول من الصوت بـ {diff:.2f}s (هيتكمّل بصمت) -> {os.path.basename(video_path)}")

    vol_filter = f",volume={gain}" if abs(gain - 1.0) > 1e-3 else ""
    af = f"aresample={sr}{vol_filter},apad"

    run([
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", audio_path,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-af", af,
        "-c:a", "aac", "-b:a", "256k", "-ar", str(sr), "-ac", "2",
        "-t", f"{v_dur:.6f}",
        output_path,
    ])

    sp_start, sp_end = detect_speech_bounds(audio_path, min(v_dur, a_dur), silence_db, silence_dur)
    return {
        "output": output_path,
        "video_dur": v_dur,
        "audio_dur": a_dur,
        "speech_start": sp_start,
        "speech_end": sp_end,
    }


def main():
    ap = argparse.ArgumentParser(description="السكريبت 1: تركيب الصوت على فيديو صامت")
    ap.add_argument("--video", "-v", required=True, help="مسار الفيديو الصامت")
    ap.add_argument("--audio", "-a", required=True, help="مسار ملف الصوت")
    ap.add_argument("--output", "-o", default=None, help="مسار الفيديو الناتج")
    ap.add_argument("--sr", type=int, default=DEFAULT_SR, help="معدل العينة (افتراضي 48000)")
    ap.add_argument("--gain", type=float, default=DEFAULT_GAIN, help="مستوى صوت المتكلم (افتراضي 1.0)")
    args = ap.parse_args()

    res = mux_voice(args.video, args.audio, args.output, sr=args.sr, gain=args.gain)
    print(f"تم تركيب الصوت: {res['output']} | المدة: {res['video_dur']:.2f}s | الكلام: [{res['speech_start']:.2f}s -> {res['speech_end']:.2f}s]")


if __name__ == "__main__":
    main()