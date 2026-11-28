"""تحميل الموديل وتحليل الصورة."""
import json
from pathlib import Path

import numpy as np
import streamlit as st
from PIL import Image, ImageOps

from settings import IMG_SIZE, NORMAL_THRESHOLD, PNEUMONIA_THRESHOLD

BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR / "model" / "pneumonia_model.keras"
CLASSES_PATH = BASE_DIR / "model" / "class_names.json"

# لو الملف أصغر من كده يبقى مش موديل حقيقي (مثلًا ملف مؤشر Git-LFS بدل الموديل)
MIN_MODEL_BYTES = 1_000_000


def model_status() -> str:
    """'ok' | 'missing' | 'pointer'  (pointer = ملف الموديل ناقص/غير مكتمل)."""
    if not (MODEL_PATH.exists() and CLASSES_PATH.exists()):
        return "missing"
    if MODEL_PATH.stat().st_size < MIN_MODEL_BYTES:
        return "pointer"
    return "ok"


@st.cache_resource(show_spinner=False)
def _load():
    from tensorflow import keras  # استيراد متأخر عشان الصفحة تفتح أسرع

    model = keras.models.load_model(MODEL_PATH, compile=False)
    with open(CLASSES_PATH, encoding="utf-8") as f:
        names = [str(n).strip().lower() for n in json.load(f)]
    if "pneumonia" not in names:
        raise ValueError(f"class_names.json must contain 'pneumonia', got {names}")
    return model, names.index("pneumonia")


def to_rgb(image: Image.Image) -> Image.Image:
    """يحوّل أي صورة (حتى 16-bit) لصورة RGB عادية بقيم 0..255."""
    image = ImageOps.exif_transpose(image)
    if image.mode in ("I;16", "I;16B", "I;16L", "I", "F"):
        arr = np.asarray(image, dtype="float32")
        lo, hi = float(arr.min()), float(arr.max())
        arr = (arr - lo) / (hi - lo) * 255 if hi > lo else np.zeros_like(arr)
        image = Image.fromarray(arr.astype("uint8"))
    return image.convert("RGB")


def preprocess(image: Image.Image) -> np.ndarray:
    img = to_rgb(image).resize(IMG_SIZE, Image.BILINEAR)
    arr = np.asarray(img, dtype="float32")  # 0..255 (التحجيم بيتم جوه الموديل)
    return np.expand_dims(arr, axis=0)


def decide(p_pneumonia: float) -> str:
    """'pneumonia' | 'normal' | 'uncertain'"""
    if p_pneumonia >= PNEUMONIA_THRESHOLD:
        return "pneumonia"
    if p_pneumonia <= NORMAL_THRESHOLD:
        return "normal"
    return "uncertain"


def analyze(image: Image.Image) -> dict:
    model, idx = _load()
    probs = model.predict(preprocess(image), verbose=0)[0]
    p = float(probs[idx])
    return {"p_pneumonia": p, "p_normal": 1.0 - p, "status": decide(p)}
