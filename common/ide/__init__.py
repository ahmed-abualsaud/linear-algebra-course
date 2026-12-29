"""تقسيمة الشاشة الأربعة: IDE و Terminal و 3D Space و Notes. تُستخدم في أي حلقة."""
from .code_pane import CodePane
from .ide import IDE
from .notes import Notes
from .panel import CENTERS, H, W, layout, panel
from .space3d import Space
from .terminal import Terminal
from .theme import ar, mono