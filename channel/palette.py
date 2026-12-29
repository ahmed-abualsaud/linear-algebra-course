"""
لوحة ألوان MACH-MATH.
كل الأسماء القديمة موجودة، فمفيش import هيتكسر.

قاعدة الكورس: u برتقالي، v تركواز، w أخضر، الرابع بنفسجي، المحصلة والعناوين دهبي.
"""

# ---- الخلفيات والأسطح ----
BG_PURE         = "#000000"  # خلفية المشاهد
BG_IDE          = "#0D0E12"  # محرر الكود والتيرمنال
BG_CARD_GOLD    = "#161308"  # كروت دافية
BG_CARD_TEAL    = "#0A1716"  # كروت باردة
BORDER_SUBTLE   = "#4A422C"  # (اتفتح) حدود ثانوية
DARK_INK        = "#141108"  # نص فوق خلفية فاتحة

# ---- الدهبي: الهوية / العناوين / المحصلة ----
GOLD_BRIGHT     = "#FFF9D2"
GOLD_LIGHT      = "#F7DC6F"
GOLD            = "#F1C40F"
GOLD_DARK       = "#B7950B"
GOLD_MUTED      = "#6E5B24"
GOLD_SHADOW     = "#221A02"

# ---- التركواز: المتجه v وشبكة الـ 3D ----
TEAL_BRIGHT     = "#5CE1D6"
TEAL            = "#4FA7A0"
TEAL_MUTED      = "#2B6661"
TEAL_GRID       = "#24524E"  # (اتفتح) خطوط الشبكة

# ---- المتجهات والتمييز ----
COPPER_TERRA    = "#FF7043"  # المتجه u
COPPER_LIGHT    = "#FF9E80"  # توهج u
BRONZE          = "#CD8B4A"  # (اتغير) برونزي فعلي، أبعد عن GOLD_LIGHT
EMERALD         = "#3DD68C"  # المتجه w / نجاح ✓
AMETHYST        = "#B388FF"  # المتجه الرابع / AI / كلمات Python

# ---- الحالات ----
CRIMSON_ERR     = "#FF3B5C"  # خطأ، ومعاه دايماً علامة ✗
ERR_SHADOW      = "#380D15"

# ---- النصوص ----
PURE_WHITE      = "#FFFFFF"  # قلب التوهج والـ highlight القوي بس
IVORY_WHITE     = "#F7F3EA"  # النص الأساسي والمعادلات
LABEL_MUTED     = "#DCD6CD"  # النص الثانوي وأسماء المحاور
SANDSTONE       = LABEL_MUTED  # اسم قديم

# ---- المحاور والإسقاطات ----
STONE_AXIS      = "#B0A89C"
STONE_DASH      = "#8D8271"