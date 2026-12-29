import argparse
import json
import math
import os
import re
import shutil
import sys
import tempfile

from step1_mux_voice import probe, run
from step2_concat_episode import AUTO, LANGS, concat_episode

# ==============================================================
# إعدادات افتراضية للموسيقى التصويرية
# ==============================================================
DEFAULT_BGM = "InThisMoment.mp3"
DEFAULT_OUTPUT = "final/final_{lang}.mp4"

BGM_FIRST_START = 0.0   # من عند أنهي ثانية تبدأ الموسيقى في أول مرة (مثلاً 7.0)
BGM_TRIM_END = 0.0      # كام ثانية تتقطع من آخر كل تكرار (0 = كاملة، مثلاً 20.0 لو آخرها واطي جداً)

V_LOW = 0.05            # مستوى الموسيقى وقت الكلام (-26 dB)
V_HIGH = 1.0            # مستوى الموسيقى في الانترو والفواصل والأوترو
RAMP = 0.8              # مدة التدرج الناعم بين العالي والواطي (ثواني)
OUT_FADE = 1.8          # مدة اختفاء الموسيقى في آخر الأوترو

AUTO_GAP_MIN = 2.0      # لو الفيديو مبعوت من بره بدون .segments.json: أقل صمت يُعتبر فاصل (ثواني)


def detect_segments_from_video(video_path, total_dur, min_gap=AUTO_GAP_MIN, silence_db=-38.0):
    """اكتشاف فواصل الصمت في أي فيديو مجمّع تلقائياً لتعلية الموسيقى فيها."""
    _, err = run([
        "ffmpeg", "-i", video_path,
        "-af", f"silencedetect=noise={silence_db}dB:d={min_gap}",
        "-f", "null", "-",
    ])
    starts = [float(m) for m in re.findall(r"silence_start:\s*([0-9.]+)", err)]
    ends = [float(m) for m in re.findall(r"silence_end:\s*([0-9.]+)", err)]

    segments = []
    for i, s in enumerate(starts):
        has_end = i < len(ends)
        e = ends[i] if has_end else total_dur
        is_outro = (not has_end) or (total_dur - e <= 0.3)
        if e > s + 0.5:
            segments.append([round(s, 3), round(total_dur if is_outro else e, 3), is_outro])
    return segments


def build_bgm_track(bgm_path, total_dur, sr, tmp_dir, first_start=0.0, trim_end=0.0):
    """تجهيز وتكرار تراك الموسيقى بالبداية والقص المطلوبين."""
    bgm_dur = float(probe(bgm_path)["format"]["duration"])
    end_t = bgm_dur - max(0.0, trim_end)
    if end_t <= 1.0:
        print(f"خطأ: مدة قص النهاية ({trim_end}s) أكبر من أو قريبة من طول الموسيقى ({bgm_dur:.1f}s)!")
        sys.exit(1)
    if first_start >= end_t - 0.5:
        print(f"خطأ: بداية الموسيقى ({first_start}s) لازم تكون أقل من نهاية المقطع ({end_t:.1f}s)!")
        sys.exit(1)

    first_dur = end_t - first_start
    rep_dur = end_t

    first_wav = os.path.join(tmp_dir, "bgm_first.wav")
    run([
        "ffmpeg", "-y", "-ss", f"{first_start:.3f}", "-t", f"{first_dur:.3f}", "-i", bgm_path,
        "-af", f"afade=t=in:st=0:d=0.15,afade=t=out:st={max(0.0, first_dur - 0.03):.3f}:d=0.03",
        "-ar", str(sr), "-ac", "2", "-c:a", "pcm_s16le", first_wav,
    ])

    if total_dur <= first_dur:
        return first_wav

    rep_wav = os.path.join(tmp_dir, "bgm_rep.wav")
    run([
        "ffmpeg", "-y", "-ss", "0", "-t", f"{rep_dur:.3f}", "-i", bgm_path,
        "-af", f"afade=t=in:st=0:d=0.03,afade=t=out:st={max(0.0, rep_dur - 0.03):.3f}:d=0.03",
        "-ar", str(sr), "-ac", "2", "-c:a", "pcm_s16le", rep_wav,
    ])

    n_reps = math.ceil((total_dur - first_dur) / rep_dur) + 1
    list_txt = os.path.join(tmp_dir, "bgm_list.txt")
    with open(list_txt, "w") as f:
        f.write(f"file '{os.path.abspath(first_wav)}'\n")
        for _ in range(n_reps):
            f.write(f"file '{os.path.abspath(rep_wav)}'\n")

    full_wav = os.path.join(tmp_dir, "bgm_full.wav")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_txt, "-c", "copy", full_wav])
    return full_wav


def make_volume_expr(segments, v_low=V_LOW, v_high=V_HIGH, ramp=RAMP, out_fade=OUT_FADE):
    expr = f"{v_low}"
    for t_in, t_out, end_fade in reversed(segments):
        if t_out <= t_in + 0.05:
            continue
        target_end = 0.0 if end_fade else v_low
        r_down = min(out_fade if end_fade else ramp, (t_out - t_in) * 0.5)
        r_up = min(ramp, (t_out - t_in) * 0.5)
        a0, a1 = t_in, t_in + r_up
        b0, b1 = max(a1, t_out - r_down), t_out
        if t_in <= 0.01:
            part = (
                f"if(lt(t,{b0:.3f}),{v_high},"
                f"{v_high}+({target_end}-{v_high})*(t-{b0:.3f})/{max(b1 - b0, 0.01):.3f})"
            )
            expr = f"if(lt(t,{b1:.3f}),{part},{expr})"
        else:
            part = (
                f"if(lt(t,{a1:.3f}),{v_low}+({v_high}-{v_low})*(t-{a0:.3f})/{max(a1 - a0, 0.01):.3f},"
                f"if(lt(t,{b0:.3f}),{v_high},"
                f"{v_high}+({target_end}-{v_high})*(t-{b0:.3f})/{max(b1 - b0, 0.01):.3f}))"
            )
            expr = f"if(between(t,{a0:.3f},{b1:.3f}),{part},{expr})"
    return expr


def add_bgm(bgm_path, video_path=None, output_path=None,
            bgm_start=BGM_FIRST_START, trim_end=BGM_TRIM_END,
            v_low=V_LOW, v_high=V_HIGH, ramp=RAMP, out_fade=OUT_FADE,
            gap_min=AUTO_GAP_MIN, keep_temp=False, step2_kwargs=None, lang="ar"):
    """يركّب الموسيقى التصويرية على الفيديو المجمّع، ولو مش موجود يستدعي السكريبت التاني لتوليده."""
    if not os.path.exists(bgm_path):
        print("ملف الموسيقى غير موجود:", bgm_path)
        sys.exit(1)

    output_path = output_path or DEFAULT_OUTPUT.format(lang=lang)
    tmp_dir = tempfile.mkdtemp(prefix=f"_tmp_step3_{lang}_", dir=".")
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    try:
        segments = None
        if not video_path:
            print("لم يتم تمرير الفيديو المجمّع -> استدعاء السكريبت التاني لتوليده...")
            merged_tmp = os.path.join(tmp_dir, "merged_from_step2.mp4")
            kw = dict(step2_kwargs or {})
            kw["output_path"] = merged_tmp
            kw["lang"] = lang
            video_path, segments = concat_episode(**kw)
        else:
            if not os.path.exists(video_path):
                print("الفيديو غير موجود:", video_path)
                sys.exit(1)
            meta_path = f"{video_path}.segments.json"
            if os.path.exists(meta_path):
                with open(meta_path) as f:
                    segments = json.load(f)["segments"]

        v_info = probe(video_path)
        total_dur = float(v_info["format"]["duration"])
        a_ref = next((s for s in v_info["streams"] if s["codec_type"] == "audio"), None)
        sr = int(a_ref.get("sample_rate", 48000)) if a_ref else 48000

        if segments is None:
            print("تحليل فواصل الصمت في الفيديو تلقائياً...")
            segments = detect_segments_from_video(video_path, total_dur, min_gap=gap_min)

        print("\nفترات علو الموسيقى:")
        for i, (s, e, fd) in enumerate(segments):
            print(f"  فترة {i:02d}: {s:7.2f}s -> {e:7.2f}s  ({'outro fade' if fd else 'swell'})")

        bgm_wav = build_bgm_track(bgm_path, total_dur, sr, tmp_dir, first_start=bgm_start, trim_end=trim_end)
        vol_expr = make_volume_expr(segments, v_low=v_low, v_high=v_high, ramp=ramp, out_fade=out_fade)

        mix = (
            f"[1:a]volume='{vol_expr}':eval=frame[bgm];"
            f"[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
            f"alimiter=limit=0.89:attack=5:release=50[aout]"
        )

        print("مكساج الموسيقى مع الفيديو...")
        run([
            "ffmpeg", "-y",
            "-i", video_path,
            "-i", bgm_wav,
            "-filter_complex", mix,
            "-map", "0:v:0", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
            "-shortest", output_path,
        ])
        print(f"تم بنجاح! الفيديو النهائي جاهز: {output_path}")
        return output_path
    finally:
        if not keep_temp and os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="السكريبت 3: تركيب الموسيقى التصويرية على الفيديو النهائي")
    ap.add_argument("--bgm", "-m", default=DEFAULT_BGM, help="مسار الموسيقى التصويرية")
    ap.add_argument("--video", "-v", default=None, help="مسار الفيديو المجمّع (لو متساب فاضي بيستدعي السكريبت 2)")
    ap.add_argument("--output", "-o", default=None, help="مسار الفيديو النهائي")
    ap.add_argument("--lang", "-l", choices=LANGS, default="ar", help="لغة الحلقة (افتراضي ar)")
    ap.add_argument("--bgm-start", type=float, default=BGM_FIRST_START, help="بداية الموسيقى في أول مرة بالثواني (افتراضي 0)")
    ap.add_argument("--trim-end", type=float, default=BGM_TRIM_END, help="قطع كام ثانية من آخر كل تكرار (0 = كاملة)")
    ap.add_argument("--v-low", type=float, default=V_LOW)
    ap.add_argument("--v-high", type=float, default=V_HIGH)
    ap.add_argument("--ramp", type=float, default=RAMP)
    ap.add_argument("--out-fade", type=float, default=OUT_FADE)
    ap.add_argument("--gap-min", type=float, default=AUTO_GAP_MIN)
    ap.add_argument("--keep-temp", action="store_true")

    # خيارات إضافية تمرَّر للسكريبت التاني لو --video مش مبعوت
    ap.add_argument("--parts", nargs="*", default=None)
    ap.add_argument("--videos-dir", default=None)
    ap.add_argument("--audios-dir", default=None)
    ap.add_argument("--intro", default=None)
    ap.add_argument("--outro", default=None)
    args = ap.parse_args()

    step2_kwargs = {}
    if args.parts:
        step2_kwargs["parts"] = args.parts
    if args.videos_dir:
        step2_kwargs["videos_dir"] = args.videos_dir
    if args.audios_dir:
        step2_kwargs["audios_dir"] = args.audios_dir
    if args.intro is not None:
        step2_kwargs["intro"] = args.intro or None
    if args.outro is not None:
        step2_kwargs["outro"] = args.outro or None

    add_bgm(
        bgm_path=args.bgm,
        video_path=args.video,
        output_path=args.output,
        bgm_start=args.bgm_start,
        trim_end=args.trim_end,
        v_low=args.v_low,
        v_high=args.v_high,
        ramp=args.ramp,
        out_fade=args.out_fade,
        gap_min=args.gap_min,
        keep_temp=args.keep_temp,
        step2_kwargs=step2_kwargs,
        lang=args.lang,
    )


if __name__ == "__main__":
    main()