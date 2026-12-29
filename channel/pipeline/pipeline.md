# خط إنتاج حلقات MACH-MATH

كل الأوامر تتنفذ من **جذر المشروع** (`linear-algebra-course/`) والبيئة الافتراضية متفعّلة (`.venv` أو `conda`).
العربي والإنجليزي كل واحد فيديو كامل مستقل، والفرق بينهم `--lang ar` أو `--lang en`.

معادلة أي حلقة نهائية:
**`intro.mp4` + مشاهد الحلقة (بصوتها) + (`closing` أو `bye`) + الأوترو المطابق له + الموسيقى الخلفية**

---

## 1. هيكل المشروع الفعلي

```text
linear-algebra-course/
├── 01-foundational/01-what-is-linear-algebra/video/
│   ├── ar/          (episode_01.py, script.py, thumbnail.py)
│   ├── en/          (episode_01.py, script.py, thumbnail.py)
│   └── shared/      (lang.py, scene01..scene07, thumbnail.py)
├── videos/
│   ├── ar/          مقاطع المشاهد الصامتة للحلقة الحالية (بالترتيب)
│   └── en/
├── audio/
│   ├── ar/          ملفات الصوت المقابلة لكل مشهد (نفس العدد والترتيب)
│   └── en/
├── channel/
│   ├── brand/       (banner.py, logo.py, well.py, intro.py, closing.py, outro.py)
│   ├── pipeline/    (pipeline.md, step1_mux_voice.py, step2_concat_episode.py, step3_add_bgm.py)
│   └── thumbnails/
├── media/brand/     عناصر البراند الجاهزة (تتولد مرة واحدة فقط)
├── final/           الفيديو النهائي الناتج
└── InThisMoment.mp3 ملف الموسيقى الخلفية
```

**قاعدة الترتيب:** السكريبتات بترتب الملفات ترتيباً رقمياً طبيعياً (`1, 2, ..., 10`).
كل فيديو في `videos/<lang>/` بيتركب عليه الصوت اللي في **نفس ترتيبه** في `audio/<lang>/`.
لازم عدد الفيديوهات = عدد ملفات الصوت. **فضّي الفولدرين قبل كل حلقة جديدة.**

---

## 2. عناصر البراند (`media/brand/`) — تتولد مرة واحدة بس

### العناصر الثابتة (الصور)

| الملف        | الاستخدام                                                                                        |
| ----------------- | --------------------------------------------------------------------------------------------------------- |
| `logo.png`      | صورة القناة (YouTube / Facebook / LinkedIn / GitHub)                                            |
| `banner.png`    | بانر القناة                                                                                     |
| `watermark.png` | العلامة المائية الشفافة جوه YouTube Studio (`Customization → Video watermark`) |
| `lockup.png`    | الشعار العريض `16:9` (غلاف GitHub / لينكدإن / العروض)                      |

### المقاطع المتحركة (الانترو + الختام + الأوترو)

| الملف                                          | الدور                                                                   |
| --------------------------------------------------- | ---------------------------------------------------------------------------- |
| `intro.mp4`                                       | الانترو الموحّد للغتين (يُضاف أول كل حلقة) |
| `closing_ar.mp4` / `closing_en.mp4`             | لقطة الختام الكاملة (تشويق للحلقة الجاية)  |
| `bye_ar.mp4` / `bye_en.mp4`                     | لقطة الوداع القصيرة                                         |
| `outro_closing_ar.mp4` / `outro_closing_en.mp4` | أوترو مبني من آخر فريم في `closing`                    |
| `outro_bye_ar.mp4` / `outro_bye_en.mp4`         | أوترو مبني من آخر فريم في `bye`                        |

### أوامر توليدها (تعيدها فقط لو غيّرت التصميم)

```bash
# 1) الانترو (واحد للغتين)
PYTHONPATH=. python -m channel.brand.intro media/brand/intro.mp4 --4k

# 2) لقطات الختام والوداع (Manim)
PYTHONPATH=. manim -qk channel/brand/closing.py ClosingAR ClosingEN ByeAR ByeEN
# (انسخ أو انقل النواتج لـ media/brand/ باسم closing_ar.mp4, closing_en.mp4, bye_ar.mp4, bye_en.mp4)

# 3) الأوترو المطابق لكل ختام
PYTHONPATH=. python -m channel.brand.outro media/brand/outro_closing_ar.mp4 --4k --after media/brand/closing_ar.mp4
PYTHONPATH=. python -m channel.brand.outro media/brand/outro_closing_en.mp4 --4k --after media/brand/closing_en.mp4
PYTHONPATH=. python -m channel.brand.outro media/brand/outro_bye_ar.mp4 --4k --after media/brand/bye_ar.mp4
PYTHONPATH=. python -m channel.brand.outro media/brand/outro_bye_en.mp4 --4k --after media/brand/bye_en.mp4
```

خيارات إضافية للانترو والأوترو: `--jobs N` (قلّله لو الرام امتلأت) و `--fps` (الافتراضي 60).

---

## 3. خطوات إنتاج أي حلقة جديدة (من الصفر للفيديو النهائي)

### الخطوة أ: رندر مشاهد الحلقة بـ Manim

عندك كل مشهد كـ Class مستقل (`Scene01` إلى `Scene07`)، وممكن ترندر كل المشاهد أو مشهد واحد:

- **للمعاينة السريعة (جودة منخفضة 480p):** استخدم `-ql`
- **للنشر 1080p:** استخدم `-qh`
- **للنشر 4K:** استخدم `-qk`

مثال للحلقة الأولى (عربي):

```bash
PYTHONPATH=. manim -qk 01-foundational/01-what-is-linear-algebra/video/ar/episode_01.py Scene01 Scene02 Scene03 Scene04 Scene05 Scene06 Scene07
```

مثال للحلقة الأولى (إنجليزي):

```bash
PYTHONPATH=. manim -qk 01-foundational/01-what-is-linear-algebra/video/en/episode_01.py Scene01 Scene02 Scene03 Scene04 Scene05 Scene06 Scene07
```

*(لو عايز ترندر الحلقة كلها مرة واحدة كملف صامت واحد بدل مشاهد متفرقة، شغّل الكلاس `Episode01` بدل `Scene01..Scene07` — لكن طريقة المشاهد المنفصلة أدق بكتير في تزامن الصوت والموسيقى).*

**رندر الصورة المصغرة (Thumbnail):**

```bash
PYTHONPATH=. manim -qk -s 01-foundational/01-what-is-linear-algebra/video/ar/thumbnail.py
PYTHONPATH=. manim -qk -s 01-foundational/01-what-is-linear-algebra/video/en/thumbnail.py
```

---

### الخطوة ب: تضمين `closing` أو `bye` في نهاية الحلقة (مهم!)

اختار **طريقة واحدة فقط** عشان ما يتكررش الختام مرتين:

- **الطريقة 1 (المفضلة والأدق):** حط `play_closing` جوه **آخر مشهد** في الحلقة (`scene07` مثلاً):

  ```python
  from channel.brand.closing import play_closing
  play_closing(self, "ar")            # أو "en" — لختام closing
  # أو للوداع القصير:
  play_closing(self, "ar", "bye")     # أو "en"
  ```

  لازم تستخدم بعدها الأوترو المطابق (`outro_closing_ar.mp4` أو `outro_bye_ar.mp4`).
- **الطريقة 2 (بدون ما تعدّل آخر مشهد):** انسخ `media/brand/closing_ar.mp4` (أو `bye_ar.mp4`) كآخر ملف في `videos/ar/` (مثلاً `08_closing.mp4`)، وحط مقابله ملف صوت صامت بنفس المدة أو صوت الختام في `audio/ar/` (مثلاً `08_closing.wav`).

---

### الخطوة ج: تجهيز الفولدرات

1. انسخ فيديوهات المشاهد المرندرة لـ `videos/ar/` بأسماء مرتبة:
   `01_scene01.mp4`, `02_scene02.mp4`, ..., `07_scene07.mp4`
2. حط ملفات الصوت المطابقة بنفس الترتيب في `audio/ar/`:
   `01_scene01.wav`, `02_scene02.wav`, ..., `07_scene07.wav`
3. كرر نفس الشيء في `videos/en/` و `audio/en/` للنسخة الإنجليزية.

> **ملاحظة التزامن:** لو ملف الصوت أطول من الفيديو بـ أكثر من `0.35` ثانية، `step1` هيقص آخره ويطلعلك تنبيه. زوّد `self.wait(...)` في المشهد أو عدّل توقيت `T_END` في `script.py` ورندر المشهد ده فقط.

---

### الخطوة د: تشغيل التجميع والموسيقى (أمر واحد لكل لغة!)

```bash
# عربي مع closing:
python channel/pipeline/step3_add_bgm.py \
  --lang ar \
  --bgm InThisMoment.mp3 \
  --bgm-start 7 \
  --trim-end 20 \
  --outro media/brand/outro_closing_ar.mp4

# إنجليزي مع closing:
python channel/pipeline/step3_add_bgm.py \
  --lang en \
  --bgm InThisMoment.mp3 \
  --bgm-start 7 \
  --trim-end 20 \
  --outro media/brand/outro_closing_en.mp4

# (لو الحلقة فيها bye بدل closing، غيّر --outro إلى:)
# --outro media/brand/outro_bye_ar.mp4
```

**الناتج النهائي:** `final/final_ar.mp4` و `final/final_en.mp4`!

---

## 4. مرجع السكريبتات التلاتة

كلهم جوه `channel/pipeline/`، وأنت في العادة بتشغّل **`step3`** فقط وهو بيشغّل `step2` اللي بيشغّل `step1` تلقائياً.

| السكريبت            | الوظيفة                                                                                                                                                                                |
| --------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `step1_mux_voice.py`      | يركّب صوت على فيديو صامت، يحافظ على مدة الفيديو، ويكتشف بداية ونهاية الكلام                                                    |
| `step2_concat_episode.py` | يجمّع: `intro` + المشاهد بصوتها + `outro` (ويوحّد الدقة والفريمات على دقة **أول مشهد**) + يكتب ملف `.segments.json`     |
| `step3_add_bgm.py`        | يركّب الموسيقى ويكررها: عالية في الانترو والفواصل والأوترو (`v-high`) وواطية وقت الكلام (`v-low`) مع تدرج ناعم |

### أهم خيارات `step3_add_bgm.py`

| الخيار                | المعنى                                                                           | الافتراضي                                |
| --------------------------- | -------------------------------------------------------------------------------------- | ------------------------------------------------- |
| `--lang`                  | `ar` أو `en`                                                                     | `ar`                                            |
| `--bgm`                   | مسار ملف الموسيقى                                                       | `InThisMoment.mp3`                              |
| `--bgm-start`             | تبدأ الموسيقى من أنهي ثانية في أول مرة فقط           | `0`                                             |
| `--trim-end`              | كام ثانية تتقص من آخر كل تكرار للموسيقى                | `0`                                             |
| `--v-low` / `--v-high`  | مستوى الموسيقى وقت الكلام / في الفواصل                  | `0.05` / `1.0`                                |
| `--ramp` / `--out-fade` | مدة التدرج الناعم / اختفاء الموسيقى آخر الأوترو | `0.8` / `1.8`                                 |
| `--intro` / `--outro`   | مسار الانترو أو الأوترو (`''` لإلغاء أي واحد)        | `media/brand/intro.mp4` و `outro_{lang}.mp4` |
| `--video`                 | لو عندك فيديو مجمّع جاهز من `step2` (يتخطى step2)         | تلقائي                                      |
| `-o`                      | اسم ومسار الناتج النهائي                                          | `final/final_<lang>.mp4`                        |

### تشغيل `step1` أو `step2` لوحدهم (عند الحاجة)

```bash
# تركيب صوت على مشهد واحد فقط:
python channel/pipeline/step1_mux_voice.py -v scene01.mp4 -a scene01.wav -o part01.mp4 --gain 1.0

# دمج حلقة بدون موسيقى (ينتج final/merged_ar.mp4):
python channel/pipeline/step2_concat_episode.py --lang ar --outro media/brand/outro_closing_ar.mp4
```

---

## 5. تعديل صغير موصى به في `step2_concat_episode.py` (اختياري)

في السطر 25 من `channel/pipeline/step2_concat_episode.py`، عندك:

```python
DEFAULT_OUTRO = "media/brand/outro_{lang}.mp4"
```

لو أغلب حلقاتك بتستخدم `closing`، غيّره إلى:

```python
DEFAULT_OUTRO = "media/brand/outro_closing_{lang}.mp4"
```

وقتها مش هتحتاج تكتب `--outro` في الأمر كل مرة (وتكتبه فقط لما تستخدم `bye`).

---

## 6. حلول المشاكل الشائعة

| الرسالة                                                             | السبب والحل                                                                                                                                      |
| -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ملف غير موجود: media/brand/outro_ar.mp4`                     | اسم الملف عندك `outro_closing_ar.mp4`؛ ابعت `--outro media/brand/outro_closing_ar.mp4` أو عدّل `DEFAULT_OUTRO` في `step2` |
| `No such file or directory: channel/step3_add_bgm.py`                    | المسار الصحيح هو `channel/pipeline/step3_add_bgm.py`                                                                                       |
| عدد الفيديوهات مش مطابق لعدد ملفات الصوت | راجع `videos/<lang>/` و `audio/<lang>/` وتأكد إنهم نفس العدد ونفس الترتيب الرقمي                                |
| `الصوت أطول من الفيديو`                                | زوّد `self.wait(...)` في المشهد (أو عدّل `T_END` في `script.py`) ورندر المشهد تاني                                |
| الانترو/الأوترو طلعوا بدقة 1080p رغم إنهم 4K | `step2` بيوحّد الكل على دقة **أول مشهد**؛ اتأكد إنك مرندر المشاهد بـ `-qk` مش `-qh`            |
