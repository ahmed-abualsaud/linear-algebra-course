import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile

COLORS = {
    "copper": "#FF7043",
    "teal": "#4FA7A0",
    "gold": "#F7DC6F",
    "bronze": "#FFD54F",
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
ASSETS_PY = os.path.join(SCRIPT_DIR, "short_assets.py")


def get_manim_cmd():
    if subprocess.run([sys.executable, "-m", "manim", "--version"],
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
        return [sys.executable, "-m", "manim"]
    known = "/home/ahmed/Projects/manim/learning/.venv/bin/manim"
    if os.path.exists(known):
        return [known]
    return ["uv", "run", "--project", PROJECT_ROOT, "manim"]


def parse_time(val):
    s = str(val).strip()
    parts = s.split(":")
    if len(parts) == 1:
        return float(parts[0])
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    raise ValueError(f"صيغة وقت غير صحيحة: {val}")


def run(cmd, env=None):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
    if p.returncode != 0:
        print(p.stderr)
        sys.exit(p.returncode)
    return p.stdout


def dur(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path])
    return float(json.loads(out)["format"]["duration"])


def find_asset(pattern):
    matches = sorted(glob.glob(pattern, recursive=True))
    if not matches:
        raise FileNotFoundError(f"لم يتم العثور على {pattern}")
    return matches[-1]


def main():
    ap = argparse.ArgumentParser(description="ماكينة استخراج YouTube Shorts بأسلوب MACH-MATH")
    ap.add_argument("-i", "--input", required=True, help="ملف الفيديو الأصلي")
    ap.add_argument("-s", "--start", required=True, help="بداية المقطع (ثواني أو MM:SS أو HH:MM:SS)")
    grp = ap.add_mutually_exclusive_group(required=True)
    grp.add_argument("-e", "--end", help="نهاية المقطع (ثواني أو MM:SS أو HH:MM:SS)")
    grp.add_argument("-d", "--duration", help="مدة المقطع بالثواني (بديل --end)")
    ap.add_argument("-o", "--output", default=None, help="اسم أو مسار الملف الناتج (اختياري)")

    # نصوص وألوان الغلاف والختام
    ap.add_argument("--kicker", default="الجبر الخطي · MACH-MATH", help="الشارة العلوية الصغيرة")
    ap.add_argument("--title", default="", help="عنوان الجذب الرئيسي فوق الفيديو")
    ap.add_argument("--footer", default="شاهد الحلقة كاملة من الرابط بالأسفل ↙", help="النص أسفل الفيديو")
    ap.add_argument("--accent", default="copper", help="لون التمييز: copper | teal | gold | bronze | #HEX")
    ap.add_argument("--brand", default="MACH - MATH", help="اسم القناة تحت النقطة المضيئة")
    ap.add_argument("--card-title", default="", help="عنوان اختياري داخل بطاقة الختام (افتراضياً بدون عنوان)")
    ap.add_argument("--outro-top", default="لو عجبتك الفكرة ..", help="السطر الأول في بطاقة الختام")
    ap.add_argument("--outro-main", default="شاهد الحلقة كاملة الآن!", help="العنوان الرئيسي في بطاقة الختام")
    ap.add_argument("--outro-sub", default="", help="وصف أو اسم الحلقة في بطاقة الختام")
    ap.add_argument("--cta", default="اضغط على الفيديو المرتبط هنا", help="نص السهم في شاشة الختام")
    ap.add_argument("--no-outro", action="store_true", help="إخراج الـ Short بدون شاشة ختامية")

    # الموسيقى
    ap.add_argument("-m", "--music", default=None, help="ملف الموسيقى الخلفية (اختياري)")
    ap.add_argument("--music-start", default="7.0", help="نقطة البداية في ملف الموسيقى (ثواني أو MM:SS)")
    ap.add_argument("--v-low", type=float, default=0.08, help="مستوى الموسيقى وقت الكلام (0.0 لو الفيديو فيه موسيقى أصلاً)")
    ap.add_argument("--v-high", type=float, default=0.78, help="مستوى الموسيقى في شاشة الختام")

    args = ap.parse_args()
    if not os.path.exists(args.input):
        sys.exit(f"الملف غير موجود: {args.input}")

    ss = parse_time(args.start)
    length = (parse_time(args.end) - ss) if args.end else parse_time(args.duration)
    if length <= 0:
        sys.exit("المدة يجب أن تكون أكبر من الصفر!")

    accent = COLORS.get(args.accent.lower(), args.accent)
    out_path = args.output
    if not out_path:
        stem = os.path.splitext(os.path.basename(args.input))[0]
        out_path = f"short_{stem}_{int(ss)}s.mp4"
    if os.path.dirname(out_path):
        os.makedirs(os.path.dirname(out_path), exist_ok=True)

    env = os.environ.copy()
    env.update({
        "SHORT_KICKER": args.kicker,
        "SHORT_TITLE": args.title,
        "SHORT_FOOTER": args.footer,
        "SHORT_ACCENT": accent,
        "SHORT_BRAND": args.brand,
        "SHORT_CARD_TITLE": args.card_title,
        "SHORT_OUTRO_TOP": args.outro_top,
        "SHORT_OUTRO_MAIN": args.outro_main,
        "SHORT_OUTRO_SUB": args.outro_sub,
        "SHORT_CTA": args.cta,
    })

    manim_cmd = get_manim_cmd()

    with tempfile.TemporaryDirectory() as tmp:
        media_dir = os.path.join(tmp, "manim")
        need_hook = any(x.strip() for x in (args.kicker, args.title, args.footer))

        # 1) رندر الـ Hook
        hook_png = None
        if need_hook:
            print("1/3 رندر عنوان الـ Short...")
            run(manim_cmd + ["-s", "-t", "-qh", "--media_dir", media_dir, ASSETS_PY, "ShortHook"], env=env)
            hook_png = find_asset(os.path.join(media_dir, "images", "**", "ShortHook*.png"))

        # 2) قص وتحويل الفيديو رأسي 1080x1920
        print("2/3 تجهيز المقطع الرأسي...")
        clip_norm = os.path.join(tmp, "clip.mp4")
        if hook_png:
            run([
                "ffmpeg", "-y", "-ss", f"{ss:.3f}", "-t", f"{length:.3f}", "-i", args.input,
                "-i", hook_png,
                "-filter_complex", "[0:v]scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,fps=60,format=yuv420p[bg];[bg][1:v]overlay=0:0[v]",
                "-map", "[v]", "-map", "0:a:0",
                "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "60",
                "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                clip_norm,
            ])
        else:
            run([
                "ffmpeg", "-y", "-ss", f"{ss:.3f}", "-t", f"{length:.3f}", "-i", args.input,
                "-vf", "scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,fps=60,format=yuv420p",
                "-map", "0:v:0", "-map", "0:a:0",
                "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "60",
                "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                clip_norm,
            ])

        clip_dur = dur(clip_norm)
        joined = clip_norm
        outro_dur = 0.0

        # 3) شاشة الختام السريعة
        if not args.no_outro:
            print("    رندر شاشة الختام السريعة (~1.9s)...")
            run(manim_cmd + ["-qh", "--media_dir", media_dir, ASSETS_PY, "ShortOutro"], env=env)
            outro_raw = find_asset(os.path.join(media_dir, "videos", "**", "ShortOutro.mp4"))
            outro_dur = dur(outro_raw)
            outro_norm = os.path.join(tmp, "outro.mp4")
            run([
                "ffmpeg", "-y", "-i", outro_raw,
                "-f", "lavfi", "-t", f"{outro_dur:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "60",
                "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                "-map", "0:v:0", "-map", "1:a:0", "-shortest", outro_norm,
            ])
            concat_txt = os.path.join(tmp, "concat.txt")
            with open(concat_txt, "w") as f:
                f.write(f"file '{clip_norm}'\nfile '{outro_norm}'\n")
            joined = os.path.join(tmp, "joined.mp4")
            run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", joined])

        total_dur = clip_dur + outro_dur

        # 4) مكساج الموسيقى الخلفية بانسيابية متوافقة مع الختام السريع
        if args.music:
            if not os.path.exists(args.music):
                sys.exit(f"ملف الموسيقى غير موجود: {args.music}")
            print("3/3 مكساج الموسيقى الخلفية...")
            bgm_ss = parse_time(args.music_start)
            if args.no_outro:
                f0 = max(0.0, total_dur - 0.7)
                vol_expr = f"if(lt(t,{f0:.3f}),{args.v_low},{args.v_low}*(1-(t-{f0:.3f})/0.7))"
            else:
                r0 = max(0.0, clip_dur - 0.2)
                r1 = r0 + 0.35
                f0 = max(r1, total_dur - 0.45)
                vol_expr = (
                    f"if(lt(t,{r0:.3f}),{args.v_low},"
                    f"if(lt(t,{r1:.3f}),{args.v_low}+({args.v_high}-{args.v_low})*(t-{r0:.3f})/0.35,"
                    f"if(lt(t,{f0:.3f}),{args.v_high},"
                    f"{args.v_high}*(1-(t-{f0:.3f})/0.45))))"
                )
            run([
                "ffmpeg", "-y",
                "-i", joined,
                "-stream_loop", "-1", "-i", args.music,
                "-filter_complex",
                f"[1:a]atrim=start={bgm_ss:.3f}:duration={total_dur:.3f},asetpts=PTS-STARTPTS,"
                f"volume='{vol_expr}':eval=frame[bgm];"
                f"[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
                f"alimiter=limit=0.89:attack=5:release=50[aout]",
                "-map", "0:v:0", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                "-shortest", out_path,
            ])
        else:
            print("3/3 حفظ الملف النهائي...")
            run(["ffmpeg", "-y", "-i", joined, "-c", "copy", out_path])

    print(f"\n✓ تم بنجاح! الملف جاهز: {out_path} ({total_dur:.1f}s)")


if __name__ == "__main__":
    main()