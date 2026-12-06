import json
import math
import os
import subprocess
import sys

# ==============================================================
# إعدادات مستوى الموسيقى (تقدر تعدلهم وتعيد التشغيل في ثواني)
# ==============================================================
V_LOW = 0.07     # مستوى الموسيقى وقت الكلام (-22 dB — هادي وميشوشش)
V_HIGH = 1       # مستوى الموسيقى في الانترو والفواصل والأوترو (-7 dB)
RAMP = 0.8       # مدة التدرج الناعم بين العالي والواطي (بالثواني)
OUT_FADE = 1.8   # مدة اختفاء الموسيقى في آخر الأوترو

# قص الموسيقى: أول مرة 0:07->3:00 ، والتكرارات 0:00->3:00
BGM_FIRST_START = 7.0
BGM_END = 180.0  # 3 دقائق (شيلنا آخر 20 ثانية)

# أوقات بداية ونهاية الكلام جوه كل مشهد (من تحليل التسجيلات الـ 9)
SPEECH_START = [6.2, 4.2, 4.2, 4.2, 4.2, 4.2, 4.2, 4.5, 4.5]
SPEECH_END   = [243.4, 228.5, 303.2, 292.4, 471.6, 231.8, 298.0, 155.2, 116.4]


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        print(p.stderr)
        sys.exit(p.returncode)
    return p.stdout


def probe(path):
    out = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path])
    return json.loads(out)


def prepare_bumper(src, dst, ref_info):
    info = probe(src)
    v_ref = next(s for s in ref_info["streams"] if s["codec_type"] == "video")
    a_ref = next((s for s in ref_info["streams"] if s["codec_type"] == "audio"), None)
    has_a = any(s["codec_type"] == "audio" for s in info["streams"])

    w, h = v_ref["width"], v_ref["height"]
    fps = v_ref["r_frame_rate"]
    pix = v_ref.get("pix_fmt", "yuv420p")
    tb = v_ref.get("time_base", "1/15360").split("/")[-1]
    sr = a_ref.get("sample_rate", "48000") if a_ref else "48000"

    vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,fps={fps},format={pix}"
    cmd = ["ffmpeg", "-y", "-i", src]
    if not has_a:
        dur = float(info["format"]["duration"])
        cmd += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", f"anullsrc=channel_layout=stereo:sample_rate={sr}"]
    cmd += [
        "-vf", vf,
        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-video_track_timescale", tb,
        "-c:a", "aac", "-b:a", "256k", "-ar", sr, "-ac", "2",
        "-map", "0:v:0", "-map", "0:a:0" if has_a else "1:a:0",
        "-shortest", dst,
    ]
    run(cmd)


def build_bgm_track(src, total_dur, sr):
    """تجهيز تراك الموسيقى: أول مرة 0:07->3:00 ثم تكرار 0:00->3:00 لنهاية الفيديو."""
    first_dur = BGM_END - BGM_FIRST_START
    rep_dur = BGM_END

    run([
        "ffmpeg", "-y", "-ss", str(BGM_FIRST_START), "-t", str(first_dur), "-i", src,
        "-af", f"afade=t=in:st=0:d=0.15,afade=t=out:st={first_dur - 0.03:.3f}:d=0.03",
        "-ar", str(sr), "-ac", "2", "-c:a", "pcm_s16le", "_bgm_first.wav",
    ])
    run([
        "ffmpeg", "-y", "-ss", "0", "-t", str(rep_dur), "-i", src,
        "-af", f"afade=t=in:st=0:d=0.03,afade=t=out:st={rep_dur - 0.03:.3f}:d=0.03",
        "-ar", str(sr), "-ac", "2", "-c:a", "pcm_s16le", "_bgm_rep.wav",
    ])

    n_reps = max(0, math.ceil((total_dur - first_dur) / rep_dur)) + 1
    with open("_bgm_list.txt", "w") as f:
        f.write(f"file '{os.path.abspath('_bgm_first.wav')}'\n")
        for _ in range(n_reps):
            f.write(f"file '{os.path.abspath('_bgm_rep.wav')}'\n")

    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "_bgm_list.txt", "-c", "copy", "_bgm_full.wav"])


def make_volume_expr(segments):
    """تبني تعبير volume متدرج لـ ffmpeg بدون أي قفزات صوت."""
    expr = f"{V_LOW}"
    for t_in, t_out, end_fade in reversed(segments):
        target_end = 0.0 if end_fade else V_LOW
        ramp_down = OUT_FADE if end_fade else RAMP
        a0, a1 = t_in, t_in + RAMP
        b0, b1 = max(a1, t_out - ramp_down), t_out
        if t_in <= 0.01:
            part = (
                f"if(lt(t,{b0:.3f}),{V_HIGH},"
                f"{V_HIGH}+({target_end}-{V_HIGH})*(t-{b0:.3f})/{max(b1-b0,0.01):.3f})"
            )
            expr = f"if(lt(t,{b1:.3f}),{part},{expr})"
        else:
            part = (
                f"if(lt(t,{a1:.3f}),{V_LOW}+({V_HIGH}-{V_LOW})*(t-{a0:.3f})/{max(a1-a0,0.01):.3f},"
                f"if(lt(t,{b0:.3f}),{V_HIGH},"
                f"{V_HIGH}+({target_end}-{V_HIGH})*(t-{b0:.3f})/{max(b1-b0,0.01):.3f}))"
            )
            expr = f"if(between(t,{a0:.3f},{b1:.3f}),{part},{expr})"
    return expr


def main():
    required = ["intro.mp4", "outro.mp4", "InThisMoment.mp3"] + [f"part-{i}.mp4" for i in range(1, 10)]
    missing = [f for f in required if not os.path.exists(f)]
    if missing:
        print("ملفات ناقصة:", missing)
        sys.exit(1)

    print("1/5 فحص وتجهيز الانترو والأوترو...")
    ref_info = probe("part-1.mp4")
    a_ref = next((s for s in ref_info["streams"] if s["codec_type"] == "audio"), None)
    sr = a_ref.get("sample_rate", "48000") if a_ref else "48000"
    prepare_bumper("intro.mp4", "_norm_intro.mp4", ref_info)
    prepare_bumper("outro.mp4", "_norm_outro.mp4", ref_info)

    clips = ["_norm_intro.mp4"] + [f"part-{i}.mp4" for i in range(1, 10)] + ["_norm_outro.mp4"]
    durs = [float(probe(c)["format"]["duration"]) for c in clips]

    starts = []
    cur = 0.0
    for d in durs:
        starts.append(cur)
        cur += d
    total_dur = cur

    with open("_concat.txt", "w") as f:
        for c in clips:
            f.write(f"file '{os.path.abspath(c)}'\n")

    print("2/5 دمج الانترو + الـ 9 مشاهد + الأوترو...")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "_concat.txt", "-c", "copy", "_voice_full.mp4"])

    print("3/5 تجهيز وتكرار تراك الموسيقى (0:07->3:00 ثم 0:00->3:00)...")
    build_bgm_track("InThisMoment.mp3", total_dur, sr)

    segments = [(0.0, starts[1] + SPEECH_START[0] - 0.1, False)]
    for k in range(8):
        t_start_gap = starts[1 + k] + SPEECH_END[k]
        t_end_gap = starts[2 + k] + SPEECH_START[k + 1] - 0.1
        if t_end_gap > t_start_gap + 1.0:
            segments.append((t_start_gap, t_end_gap, False))
    segments.append((starts[9] + SPEECH_END[8] + 0.2, total_dur, True))

    print("\nفترات علو الموسيقى (بالثواني):")
    for idx, (s, e, fd) in enumerate(segments):
        print(f"  فترة {idx:02d}: {s:7.2f}s -> {e:7.2f}s  ({'outro fade' if fd else 'swell'})")

    vol_expr = make_volume_expr(segments)
    with open("_filter.txt", "w") as f:
        f.write(
            f"[1:a]volume='{vol_expr}':eval=frame[bgm];"
            f"[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
            f"alimiter=limit=0.89:attack=5:release=50[aout]"
        )

    print("\n4/5 مكساج الصوت والموسيقى الخلفية...")
    run([
        "ffmpeg", "-y",
        "-i", "_voice_full.mp4",
        "-i", "_bgm_full.wav",
        "-filter_complex_script", "_filter.txt",
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
        "-shortest", "final_episode_6.mp4",
    ])

    print("5/5 تنظيف الملفات المؤقتة...")
    for tmp in (
        "_norm_intro.mp4", "_norm_outro.mp4", "_concat.txt", "_voice_full.mp4",
        "_bgm_first.wav", "_bgm_rep.wav", "_bgm_list.txt", "_bgm_full.wav", "_filter.txt",
    ):
        if os.path.exists(tmp):
            os.remove(tmp)

    print("\nتم بنجاح! الفيديو النهائي جاهز: final_episode_6.mp4")


if __name__ == "__main__":
    main()