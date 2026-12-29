---
title: AI Media Assistant
sdk: gradio
app_file: app.py
---

# مساعد الذكاء الاصطناعي الشامل

تطبيق Python بواجهة Gradio للإجابة عن الأسئلة وتوليد الصور والفيديو عبر Hugging Face Inference Providers.

## التشغيل داخل GitHub Codespaces

1. أضف السر `HF_TOKEN` في إعدادات Codespaces بصلاحية **Inference Providers**.
2. افتح المستودع داخل Codespaces وانتظر اكتمال تثبيت `requirements.txt`.
3. شغّل التطبيق:

```bash
python app.py
```

## التشغيل المحلي

```bash
cp .env.example .env
pip install -r requirements.txt
python app.py
```
