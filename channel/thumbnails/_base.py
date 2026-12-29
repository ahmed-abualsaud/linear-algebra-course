"""ثوابت التخطيط الموحّد لكل الـ thumbnails."""
from manim import *
import numpy as np

from channel.palette import (
    GOLD_BRIGHT, GOLD_LIGHT, GOLD, GOLD_DARK, GOLD_MUTED,
    STONE_AXIS, STONE_DASH, COPPER_TERRA, BRONZE, IVORY_WHITE, LABEL_MUTED, TEAL,
)


THUMB_BG = "#070503"
THUMB_FONT = "Cairo"
TEAL_LIGHT = interpolate_color(ManimColor(TEAL), ManimColor(IVORY_WHITE), 0.35)  # teal أفتح للتسميات

# ثوابت التخطيط الموحّد لكل الـ Thumbnails
TITLE_CX = 3.70
FRAME_FX = 6.85
FRAME_TOP = 3.78
MARGIN = 0.45  # مسافة موحدة بين الإطار وبين العنوان / اسم القناة

# ثوابت الشبكة المستقيمة الموحّدة (Unified Coordinate Grid)
GRID_BOX = (-6.65, 6.65, -3.58, 3.58)
GRID_ORIGIN = np.array([-3.45, -1.25, 0.0])  # مساحة ممتازة للرسم على الشمال وبعيد عن MACH-MATH والعنوان
GRID_ORIGIN_LTR = np.array([2.65, -1.25, 0.0])  # للنسخ LTR: الرسمة في المساحة الفاضية يمين العنوان (بعيدة عنه شوية)
GRID_STEP = 0.85

# مكان النقطة (شخصية القناة) الافتراضي
CHAR_POS = np.array([-4.9, -0.85, 0.0])

# متجها الأساس بعد التحويل (اتجاهات محاور الشبكة المائلة) ووحدة الأساس بعدد خطوات الشبكة
BASIS_E1 = np.array([1.08, 0.32]) * GRID_STEP
BASIS_E2 = np.array([-0.40, 0.94]) * GRID_STEP
BASIS_UNIT = 2

# أصل رسمة المتجه (الحلقة 02): RTL = الرسمة على الشمال، LTR = على اليمين
VECTOR_ORIGIN = np.array([-5.30, -2.20, 0.0])
VECTOR_ORIGIN_LTR = np.array([0.30, -2.20, 0.0])
VECTOR_STEPS = (6, 4)  # مركّبات المتجه البطل بعدد خطوات الشبكة