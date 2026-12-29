import argparse
import json
import os
import re
import shutil
import sys
import tempfile

from step1_mux_voice import detect_speech_bounds, mux_voice, probe, run

# ==============================================================
# إعدادات افتراضية (تستعمل لو شغّلت السكريبت مباشرة أو من السكريبت التالت بدون args)
# ==============================================================
# (أ) لو الفصول جاهزة بالصوت من السكريبت الأول حط مساراتها هنا:
DEFAULT_PARTS = []
# (ب) لو لسه صامتة ومعاها الصوت، سيب DEFAULT_PARTS فاضية وحط الفيديوهات والصوت هنا (أو استخدم الفولدرات):
DEFAULT_VIDEOS = []
DEFAULT_AUDIOS = []
# المسارات بتتحدد من اللغة (--lang)، وكلها نسبةً للفولدر اللي بتشغّل منه (جذر المشروع)
LANGS = ("ar", "en")
DEFAULT_VIDEOS_DIR = "videos/{lang}"
DEFAULT_AUDIOS_DIR = "audio/{lang}"

DEFAULT_INTRO = "media/brand/intro.mp4"             # الانترو واحد للغتين
DEFAULT_OUTRO = "media/brand/outro_{lang}.mp4"      # الأوترو متولد من لقطة ختام اللغة
DEFAULT_OUTPUT = "final/merged_{lang}.mp4"
AUTO = "auto"                                       # "auto" = المسار الافتراضي، None أو "" = من غير
DEFAULT_SR = 48000


def natural_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", os.path.basename(s))]


def list_sorted_files(folder, exts):
    if not folder or not os.path.isdir(folder):
        return []
    return sorted(
        [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(exts)],
        key=natural_key,
    )


def prepare_bumper(src, dst, ref_info, sr):
    """يوحّد دقة ومعدل فريمات الانترو والأوترو ليطابق فيديوهات الفصول."""
    info = probe(src)
    v_ref = next(s for s in ref_info["streams"] if s["codec_type"] == "video")
    has_a = any(s["codec_type"] == "audio" for s in info["streams"])

    w, h = v_ref["width"], v_ref["height"]
    fps = v_ref["r_frame_rate"]
    pix = v_ref.get("pix_fmt", "yuv420p")
    tb = v_ref.get("time_base", "1/15360").split("/")[-1]

    vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,fps={fps},format={pix}"
    cmd = ["ffmpeg", "-y", "-i", src]
    if not has_a:
        dur = float(info["format"]["duration"])
        cmd += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", f"anullsrc=channel_layout=stereo:sample_rate={sr}"]
    cmd += [
        "-vf", vf,
        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-video_track_timescale", tb,
        "-c:a", "aac", "-b:a", "256k", "-ar", str(sr), "-ac", "2",
        "-map", "0:v:0", "-map", "0:a:0" if has_a else "1:a:0",
        "-shortest", dst,
    ]
    run(cmd)


def concat_episode(parts=None, videos=None, audios=None, videos_dir=None, audios_dir=None,
                   intro=AUTO, outro=AUTO, output_path=None,
                   sr=DEFAULT_SR, gain=1.0, keep_temp=False, lang="ar"):
    """
    يدمج الفصول + الانترو + الأوترو في فيديو واحد.
    لو parts مبعوتة: يستخدمها مباشرة.
    لو مش مبعوتة: يستدعي السكريبت الأول لتركيب الصوت على كل فصل الأول.
    """
    intro = DEFAULT_INTRO if intro == AUTO else intro
    outro = DEFAULT_OUTRO.format(lang=lang) if outro == AUTO else outro
    output_path = output_path or DEFAULT_OUTPUT.format(lang=lang)
    for bumper in (intro, outro):              # بدل ما يطلع الفيديو من غيرهم من غير ما تاخد بالك
        if bumper and not os.path.exists(bumper):
            print(f"ملف غير موجود: {bumper}\n(لو مش عايزه ابعت --intro '' أو --outro '')")
            sys.exit(1)

    tmp_dir = tempfile.mkdtemp(prefix=f"_tmp_step2_{lang}_", dir=".")
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    try:
        voiced_parts = []
        speech_bounds = []

        if parts:
            print(f"استخدام {len(parts)} فصول جاهزة بالصوت...")
            for p in parts:
                if not os.path.exists(p):
                    print("ملف غير موجود:", p)
                    sys.exit(1)
                dur = float(probe(p)["format"]["duration"])
                sp_s, sp_e = detect_speech_bounds(p, dur)
                voiced_parts.append(p)
                speech_bounds.append((sp_s, sp_e))
        else:
            # اكتشاف الفيديوهات الصامتة وملفات الصوت واستدعاء السكريبت الأول
            vids = list(videos) if videos else list_sorted_files(videos_dir or DEFAULT_VIDEOS_DIR.format(lang=lang), (".mp4", ".mov", ".mkv"))
            auds = list(audios) if audios else list_sorted_files(audios_dir or DEFAULT_AUDIOS_DIR.format(lang=lang), (".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"))
            if not vids or len(vids) != len(auds):
                print(f"خطأ: لازم تبعت --parts جاهزة، أو فيديوهات ({len(vids)}) مطابقة لعدد ملفات الصوت ({len(auds)})!")
                sys.exit(1)

            print(f"مفيش فصول جاهزة بالصوت -> استدعاء السكريبت الأول لتركيب الصوت على {len(vids)} فصل...")
            for i, (vp, ap) in enumerate(zip(vids, auds), 1):
                out_p = os.path.join(tmp_dir, f"part_{i:02d}.mp4")
                res = mux_voice(vp, ap, out_p, sr=sr, gain=gain)
                voiced_parts.append(out_p)
                speech_bounds.append((res["speech_start"], res["speech_end"]))
                print(f"  فصل {i:02d}: {res['video_dur']:.2f}s | كلام [{res['speech_start']:.2f}s -> {res['speech_end']:.2f}s]")

        ref_info = probe(voiced_parts[0])
        clips = []
        has_intro = bool(intro)
        has_outro = bool(outro)
        video = next(s for s in ref_info["streams"] if s["codec_type"] == "video")
        print(f"دقة الحلقة: {video['width']}x{video['height']} @ {video['r_frame_rate']} fps (الانترو والأوترو هيتظبطوا عليها)")

        if has_intro:
            print("تجهيز الانترو...")
            intro_norm = os.path.join(tmp_dir, "norm_intro.mp4")
            prepare_bumper(intro, intro_norm, ref_info, sr)
            clips.append(("intro", intro_norm))

        for i, p in enumerate(voiced_parts, 1):
            clips.append((f"scene_{i:02d}", p))

        if has_outro:
            print("تجهيز الأوترو...")
            outro_norm = os.path.join(tmp_dir, "norm_outro.mp4")
            prepare_bumper(outro, outro_norm, ref_info, sr)
            clips.append(("outro", outro_norm))

        durs = [float(probe(path)["format"]["duration"]) for _, path in clips]
        starts = []
        cur = 0.0
        for d in durs:
            starts.append(cur)
            cur += d
        total_dur = cur

        concat_txt = os.path.join(tmp_dir, "concat.txt")
        with open(concat_txt, "w") as f:
            for _, path in clips:
                f.write(f"file '{os.path.abspath(path)}'\n")

        print("دمج كل المقاطع في فيديو واحد...")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", output_path])

        # حساب وحفظ فترات الصمت بين الفصول عشان السكريبت التالت يستخدمها بدقة
        first_idx = 1 if has_intro else 0
        n_scenes = len(voiced_parts)
        segments = []
        t_first = starts[first_idx] + speech_bounds[0][0] - 0.1
        if t_first > 0.5:
            segments.append([0.0, round(t_first, 3), False])
        for k in range(n_scenes - 1):
            t_s = starts[first_idx + k] + speech_bounds[k][1]
            t_e = starts[first_idx + k + 1] + speech_bounds[k + 1][0] - 0.1
            if t_e > t_s + 1.0:
                segments.append([round(t_s, 3), round(t_e, 3), False])
        t_end = starts[first_idx + n_scenes - 1] + speech_bounds[-1][1] + 0.2
        if total_dur > t_end + 0.5:
            segments.append([round(t_end, 3), round(total_dur, 3), True])

        meta_path = f"{output_path}.segments.json"
        with open(meta_path, "w") as f:
            json.dump({"total_dur": total_dur, "segments": segments}, f, indent=2)

        print(f"تم الدمج بنجاح: {output_path} ({total_dur:.2f}s)")
        return output_path, segments
    finally:
        if not keep_temp and os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="السكريبت 2: تجميع الفصول + الانترو + الأوترو")
    ap.add_argument("--parts", nargs="*", default=None, help="مسارات فيديوهات الفصول الجاهزة بالصوت")
    ap.add_argument("--videos", nargs="*", default=None, help="مسارات فيديوهات الفصول الصامتة (لو مش باعت --parts)")
    ap.add_argument("--audios", nargs="*", default=None, help="مسارات صوت الفصول (لو مش باعت --parts)")
    ap.add_argument("--lang", "-l", choices=LANGS, default="ar", help="لغة الحلقة (افتراضي ar)")
    ap.add_argument("--videos-dir", default=None, help="فولدر الفيديوهات الصامتة")
    ap.add_argument("--audios-dir", default=None, help="فولدر ملفات الصوت")
    ap.add_argument("--intro", default=AUTO, help="مسار الانترو (حط '' لإلغائه)")
    ap.add_argument("--outro", default=AUTO, help="مسار الأوترو (حط '' لإلغائه)")
    ap.add_argument("--output", "-o", default=None, help="مسار الفيديو المجمّع الناتج")
    ap.add_argument("--sr", type=int, default=DEFAULT_SR)
    ap.add_argument("--gain", type=float, default=1.0)
    ap.add_argument("--keep-temp", action="store_true")
    args = ap.parse_args()

    concat_episode(
        parts=args.parts or DEFAULT_PARTS or None,
        videos=args.videos or DEFAULT_VIDEOS or None,
        audios=args.audios or DEFAULT_AUDIOS or None,
        videos_dir=args.videos_dir,
        audios_dir=args.audios_dir,
        intro=args.intro or None,
        outro=args.outro or None,
        output_path=args.output,
        sr=args.sr,
        gain=args.gain,
        keep_temp=args.keep_temp,
        lang=args.lang,
    )


if __name__ == "__main__":
    main()