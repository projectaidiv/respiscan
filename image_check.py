"""فحص بسيط: هل الصورة تشبه أشعة سينية (X-ray) للصدر؟

ده فلتر مبدئي بسيط (مش ذكاء اصطناعي) بيمنع الصور الواضح إنها مش أشعة
(صور ملونة، صور صغيرة جدًا، صور لونها واحد...).
"""
import numpy as np
from PIL import Image

from inference import to_rgb
from settings import MIN_SIDE_PX


def check_xray(image: Image.Image):
    """يرجع (True, None) لو الصورة مقبولة، أو (False, كود_السبب)."""
    w, h = image.size
    if min(w, h) < MIN_SIDE_PX:
        return False, "too_small"
    if not 0.5 <= w / h <= 2.0:
        return False, "bad_ratio"

    small = to_rgb(image)
    small.thumbnail((256, 256))
    arr = np.asarray(small, dtype="float32")

    # أشعة X-ray رمادية: الفرق بين قنوات اللون الثلاثة قريب من صفر
    chroma = float((arr.max(axis=2) - arr.min(axis=2)).mean())
    if chroma > 25:
        return False, "colorful"

    # صورة فاضية أو لونها واحد تقريبًا
    if float(arr.mean(axis=2).std()) < 10:
        return False, "flat"

    return True, None
