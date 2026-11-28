# سجل التحقق المحلي — MOTIONFORGE 0.1.0

**تاريخ التنفيذ:** 28 نوفمبر 2026. هذا سجل للبيئة التي نُفذت فيها الاختبارات فقط، وليس ضمان توافق على كل الأنظمة.

## بيئة الاختبار

- Python 3.13.5
- Node.js 22.16.0 / npm 10.9.2
- FFmpeg وFFprobe متاحان من PATH
- OpenCV 4.13.0 وPyTorch 2.10.0+cpu موجودان في بيئة الاختبار
- PySceneDetect وOpenTimelineIO وMCP SDK وWhisperX لم تكن مثبتة في البيئة
- لم يكن GitHub Token أو Hugging Face Token متاحًا

## الاختبارات المنفذة

- `python -m compileall -q src tests`: نجاح.
- `pytest -q`: 29 اختبارًا تغطي timeline/cache/fingerprints/shot scoring/rhythm ranking/rights ledger/stock cache/research bundle/HyperFrames HTML، بما فيها التأكد أن خطة بدون عناصر جرافيك تنتج Overlay فارغًا لا عنوانًا افتراضيًا، وأن OTIO lane packing لا يفقد تزامن طبقات الجرافيك المتداخلة.
- تثبيت الحزمة محليًا باستخدام `pip install -e . --no-deps --no-build-isolation`: نجاح. تعذر اختبار بناء العزلة/تحميل متطلبات PyPI لأن بيئة التنفيذ لا تملك اتصال DNS خارجي.
- `motionforge doctor`: نجح وفحص FFmpeg/FFprobe/Python/Node.
- `motionforge analyze` على ملف الاختبار السابق `/mnt/data/1000092996.mp4`: نجح؛ المدة 36.522993 ثانية، 768×576، 24fps، 16 تغيرًا بصريًا مرشحًا في هذه النسخة من الكاشف.
- `motionforge plan` ثم `motionforge validate`: نجح؛ الخطة صالحة مع 18 علامة مرشحة ومسارات V1/G1/S1/M1.
- `workflow_state.json`: تم اختبار التسلسل ومنع القفز بين المراحل وبوابتي الحقوق وQC.
- `motionforge build-overlay`: أنشأ HTML شفافًا وpackage.json مع HyperFrames 0.9.104 وGSAP 3.12.5.
- تم إنشاء طبقة VP9 WebM Alpha اصطناعية ثم تركيبها فعليًا على الفيديو المصدر عبر FFmpeg؛ خرج MP4 بقي 36.522993 ثانية، 768×576، 24fps، مع الصوت، وفحص metadata أعطى PASS. التقرير: `examples/validation/reference_001_smoke_test.json`.
- تم اختبار أن انتهاء Overlay قبل الفيديو لا يقطع نهاية المصدر (`eof_action=pass`, `repeatlast=0`).

## ما لم يُختبر

- تنزيل وتثبيت HyperFrames وتشغيل `lint/inspect/render`؛ الشبكة الخارجية غير متاحة في بيئة البناء.
- MCP runtime لأن MCP SDK غير مثبت.
- WhisperX وASR لأن WhisperX غير مثبت ولم تُنزّل نماذجه.
- librosa Beat Analysis لأن الاعتماد الاختياري غير مثبت.
- PySceneDetect/OTIO adapters لأنهما غير مثبتين.
- الاستدعاءات الخارجية الحية لـGitHub/GitLab/Codeberg/Hugging Face/Openverse/Poly Haven/arXiv/Pexels/Pixabay بسبب عدم توفر DNS أو مفاتيح API.
- GitHub Actions Research Watch لم يُشغّل من داخل هذه البيئة؛ يحتاج رفع المستودع إلى GitHub وتشغيل الـworkflow هناك.
- لم نختبر الحصول على مفاتيح Pexels الجديدة؛ مركز مساعدة Pexels أعلن توقف إصدار مفاتيح جديدة بتاريخ 28 نوفمبر 2026.
- رندر HyperFrames الحقيقي (`npm install`, `lint`, `check`, `render`)؛ لم يكن اتصال npm متاحًا.
- أي جودة إخراجية إبداعية نهائية أو مراجعة بشرية؛ اختبار Compositing الاصطناعي يثبت مسار التركيب الفني فقط، والخطة الأصلية لا تزال DRAFT، ولم ينتج منها master إبداعي نهائي.

## ملفات التحقق

يُحفظ تقرير الاختبار النموذجي تحت `examples/validation/` عند إرفاقه. لا تضع ملفات الفيديو الخام أو أسرار API في المستودع.
