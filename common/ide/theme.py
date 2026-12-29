"""ألوان وخطوط التقسيمة (من هوية القناة)."""
from html import escape

from manim import MarkupText, Text

from channel.palette import (
    COPPER_TERRA, GOLD, GOLD_LIGHT, GOLD_MUTED,
    IVORY_WHITE, SANDSTONE, STONE_AXIS, TEAL,
)

# خلفيات رمادي محايد (مريحة للعين)، والذهبي للهوية والنتيجة بس
PANEL, BORDER = "#15161A", "#3A3D45"
EDITOR, BAR, ACTIVE_LINE = "#0F1012", "#181A1F", "#262930"
CORAL = COPPER_TERRA
TERM_BG = "#08090A"
TXT, DIM, TITLE = IVORY_WHITE, STONE_AXIS, GOLD_LIGHT
MONO = "DejaVu Sans Mono"


def ar(txt, size=26, color=TXT, bold=False):
    body = escape(txt, quote=False)
    if bold:
        body = f"<b>{body}</b>"
    return MarkupText(body, font="Cairo", font_size=size, color=color)


def mono(txt, size=14, color=TXT):
    # نرسم بحجم كبير ونصغّر عشان Pango ما يخربش المسافات بين الحروف
    return Text(txt, font=MONO, font_size=48, color=color,
                disable_ligatures=True).scale(size / 48)


def syntax_colors(code):
    """لون لكل حرف (من غير المسافات) حسب Pygments، بألوان القناة."""
    from pygments.lexers import PythonLexer
    from pygments.token import Comment, Keyword, Name, Number, Operator, String

    table = [(Comment, STONE_AXIS), (Keyword, COPPER_TERRA), (Operator.Word, COPPER_TERRA),
             (String, GOLD_LIGHT), (Number, TEAL), (Name.Builtin, GOLD),
             (Name.Function, GOLD), (Operator, COPPER_TERRA)]
    out = []
    for token, value in PythonLexer().get_tokens(code):
        color = next((c for t, c in table if token in t), IVORY_WHITE)
        out += [color for ch in value if not ch.isspace()]
    return out