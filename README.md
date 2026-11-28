---
title: RespiScan
emoji: 🫁
colorFrom: green
colorTo: blue
sdk: streamlit
sdk_version: 1.44.1
python_version: "3.11"
app_file: app.py
pinned: false
---

# 🫁 RespiScan | مساعد ذكي لأشعة الصدر

موقع يستقبل صورة **أشعة سينية للصدر (Chest X-ray)** ويعرض تقييمًا مبدئيًا: **التهاب رئوي مرجّح / سليم مرجّح / غير مؤكد (راجع الطبيب)**، مع معلومات مبسطة عن الالتهاب الرئوي (عربي + إنجليزي).

> ⚠️ مشروع تعليمي فقط. النتيجة ليست تشخيصًا طبيًا، والقرار النهائي للطبيب.

---

## 📁 محتويات المشروع

| الملف | وظيفته |
|---|---|
| `app.py` | الموقع نفسه (Streamlit) |
| `settings.py` | الإعدادات (اسم الموقع، حدود القرار) |
| `i18n.py` | كل نصوص الموقع عربي/إنجليزي |
| `medical_info.py` | معلومات الالتهاب الرئوي المبسطة |
| `inference.py` | تحميل الموديل وتحليل الصورة |
| `image_check.py` | فحص إن الصورة تشبه أشعة سينية |
| `ui.py` | الشكل (الألوان والشعار) |
| `assets/` | الشعار |
| `training/train_pneumonia_colab.ipynb` | نوتبوك تدريب الموديل (على Google Colab) |
| `model/` | هنا بتحط ملف الموديل بعد التدريب |
| `requirements.txt` | المكتبات المطلوبة |

---

## 🚀 الخطوات (من الصفر)

### الخطوة 1: تدريب الموديل على Google Colab (مجاني)

1. ادخل على https://colab.research.google.com بحساب Google.
2. **File ← Upload notebook** وارفع `training/train_pneumonia_colab.ipynb`.
3. **Runtime ← Change runtime type** ← اختار **T4 GPU** ← **Save**.
4. **Runtime ← Run all**. الخلية الثانية ممكن تطلب تسجيل دخول Kaggle:
   - اعمل حساب مجاني على https://www.kaggle.com
   - **Settings ← API ← Create New Token**، وحط الـ username و key في المربع اللي بيظهر.
5. استنى 15–25 دقيقة. في الآخر هينزل `pneumonia_results.zip` تلقائيًا (لو المتصفح منعه، اسمح بالتنزيل).
6. فك الضغط. هتلاقي:
   - `pneumonia_model.keras` و `class_names.json` ← **انسخهم داخل فولدر `model/`**.
   - `results.json` و `confusion_matrix.png` و `training_curves.png` ← للتقرير.
7. **مهم:** في آخر خلية في Colab هيتطبع سطر زي `tensorflow-cpu==2.xx.x`. لو الرقم **مختلف** عن اللي في `requirements.txt` (2.20.0)، غيّر السطر في `requirements.txt` ليطابقه. ده بيمنع أشهر مشكلة (فشل تحميل الموديل بعد الرفع).
8. الأرقام الجاهزة للتقرير بتتطبع في نفس الخلية تحت عنوان «ملخص للتقرير».

### الخطوة 2 (اختيارية): تجربة الموقع على جهازك

```bash
pip install -r requirements.txt
streamlit run app.py
```
(محتاج Python 3.10 أو 3.11 أو 3.12)

### الخطوة 3: الرفع على Hugging Face Spaces (مجاني)

1. اعمل حساب مجاني على https://huggingface.co
2. **New ← Space** ← اكتب اسم، اختار **SDK: Streamlit** و **Hardware: CPU basic (Free)** و **Public** ← **Create Space**.
3. تبويب **Files** ← **Add file ← Upload files**.
4. ارفع **كل محتويات** فولدر المشروع (بما فيها فولدر `model` وفيه الموديل، و`README.md` و`.streamlit`) ← **Commit changes**.
   - ملف الموديل أكبر من 10MB: بيترفع تلقائيًا بنظام LFS (متقلقش).
5. استنى كام دقيقة لحد ما الحالة تبقى **Running**.

> الاستضافة المجانية بتنام لو محدش استخدمها فترة، وبتصحى لما حد يفتحها (بياخد دقيقة).

---

## ✏️ تعديل الاسم أو حدود القرار
افتح `settings.py`:
- `APP_NAME`: اسم الموقع.
- `PNEUMONIA_THRESHOLD` / `NORMAL_THRESHOLD`: حدود النتائج التلاتة. (لو غيّرتهم، غيّر نفس القيم في خلية التقييم في النوتبوك عشان أرقام التقرير تطابق الموقع.)

## 🛠️ مشاكل شائعة

| المشكلة | الحل |
|---|---|
| "ملف الموديل غير موجود" | تأكد إن `pneumonia_model.keras` و `class_names.json` جوه فولدر `model` |
| "ملف الموديل غير مكتمل" | الملف اترفع ناقص. أعد رفع `pneumonia_model.keras` الكامل |
| "تعذّر تحميل الموديل" | إصدار TensorFlow مختلف: غيّر `tensorflow-cpu==...` في `requirements.txt` لنفس الرقم المطبوع في Colab (أو الموجود في `results.json`) |
| رفع الصورة بيفشل على Hugging Face | تأكد إن `.streamlit/config.toml` اترفع |
| الموقع بيرفض صورة | لازم تكون أشعة سينية رمادية وواضحة (مش صورة ملونة أو لقطة شاشة) |
| Colab وقف قبل ما يخلص | Run all تاني (أو قلل `epochs` في خليتي التدريب) |
| Kaggle طلب تسجيل دخول | اتبع خطوة 4 في الخطوة 1 |

## ⚠️ حدود المشروع
نسخة تعليمية بفئتين فقط (التهاب رئوي / سليم). مش بتفرّق بين بكتيري وفيروسي ومش بتكشف أمراض الصدر التانية. الأداء متقاس على داتا واحدة من Kaggle وممكن يختلف على صور من أجهزة تانية. مش بديل عن الطبيب.
