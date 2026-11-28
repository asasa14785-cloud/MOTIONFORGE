# تشغيل سريع

## A) تحليل فيديو جديد

```bash
python scripts/analyze_video.py input.mp4 --out analysis
```

ينشئ:
- `probe.json` خصائص الفيديو.
- `candidate_changes.csv` نقاط التغير المرشحة.
- `contact_sheet.jpg` فريمات معاينة دورية.

## B) رندر طبقة شفافة من Remotion

المبدأ: composition تبدأ بخلفية شفافة ولا تستورد الفيديو الأساسي كـbackground. استورد فقط طبقات الكتابة والأشكال والـUI. اضبط المقاس وFPS ليطابقا الفيديو الهدف.

مثال ProRes 4444:

```bash
npx remotion render src/index.ts Main out/overlay.mov \
  --image-format=png --pixel-format=yuva444p10le \
  --codec=prores --prores-profile=4444
```

مثال WebM Alpha (إذا كان التطبيق المستهلك يدعم Alpha): اضبط الـcodec إلى VP9 والـpixel format إلى `yuva420p` وفق إعدادات Remotion الموثقة.

## C) تركيب الطبقة على الفيديو

```bash
bash scripts/composite_alpha.sh input.mp4 overlay.mov final.mp4
```

## D) توزيع المشروع

احتفظ بأربعة أشياء منفصلة:
1. ملف الفيديو الأصلي كما استلمته.
2. Timeline/JSON يحدد مواضع الوحدات.
3. ملفات الجرافيك المصدرية أو مشروع Remotion/Natron.
4. Rendered overlay مع Alpha.

لا تسلّم الـOverlay وحده باعتباره الفيديو النهائي، ولا تحذف ملف المصدر أو توقيته المرجعي.
