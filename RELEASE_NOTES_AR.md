# MOTIONFORGE v0.1.0 — Release Notes

## ما تتضمنه النسخة
- Python CLI مع أدوات فحص الفيديو، إنشاء المشاريع، تخطيط التحرير، بناء Overlay، التركيب، QC، البحث وتسجيل الحالة.
- MCP Server اختياري لأدوات الوكيل.
- موصلات بحث GitHub/GitLab/Codeberg/Hugging Face/arXiv/Openverse/Poly Haven/Pexels/Pixabay وروابط اكتشاف البراءات.
- سجل لأدوات الإنتاج والأصول والبراءات، مع فصل تراخيص الكود عن الأوزان والبيانات والأصول.
- تسع مهارات متخصصة للمدير الإبداعي والمونتاج والموشن وVFX والصوت واللون والأصول والبحث والجودة.
- 36 عقدة/تعريف Motion قابلة لإعادة التركيب في `registry/motion_modules.yaml`.
- State Graph يفرض مراحل الإنتاج وبوابات الحقوق وQC.
- خوارزميتا ترتيب اللقطات ومحاذاة توقيتات القطع.
- مثال تكامل HyperFrames 0.9.104 وGSAP 3.12.5، يتطلب Node.js 22+ وFFmpeg.
- GitHub Actions أسبوعي لإنتاج بحث Snapshot دون تثبيت أو تنفيذ المصادر المكتشفة.

## نتائج التحقق المحلي
- 29 اختبارًا آليًا ناجحًا.
- فحص JSON وYAML ناجح.
- تثبيت Editable محلي وبناء Wheel ناجحان.
- اختبار حقيقي لتركيب طبقة WebM Alpha اصطناعية فوق الفيديو المرجعي؛ الناتج حافظ على مدة 36.523 ثانية، المقاس 768×576، و24fps، والصوت موجود. فحص metadata PASS.

## ما لم يتم اختباره / غير مكتمل
- HyperFrames `npm install/lint/inspect/render` لم يعمل في بيئة البناء لعدم توفر اتصال npm الخارجي؛ جرى التحقق من HTML وpackage pin فقط.
- MCP SDK وWhisperX وPySceneDetect وOpenTimelineIO وlibrosa لم تُثبت كلها في بيئة التحقق. هي إضافات اختيارية.
- البحث الحي في GitHub/Hugging Face/Openverse/Pexels/Pixabay/Poly Haven/arXiv لم يُختبر بسبب عدم توفر الشبكة أو مفاتيح API.
- لا يوجد حتى الآن نموذج VLM مدمج لتحليل كل فريم تلقائيًا، ولا object tracking/roto/segmentation تنفيذي جاهز في النسخة الأساسية.
- Shot scoring وRhythm ranking يعتمدان على إشارات يدخلها الوكيل/محلل الرؤية؛ لا يستخرجان فهمًا دلاليًا مستقلًا وحدهما.
- Delta Render Cache يدير بصمات الاعتماديات والإبطال؛ ليس Smart Render حقيقيًا على مستوى كل Frame/segment.
- لا يحتوي الإصدار على إخراج مونتاج إبداعي نهائي للفيديو الاختباري. اختبار Alpha Compositing كان تقنيًا بطبقة اصطناعية فقط.

## تشغيل أول مرة
اقرأ `README_AR.md` ثم `SYSTEM_PROMPT_AR.md`، وثبّت باستخدام `scripts/install-linux.sh` أو `scripts/install-windows.ps1`. شغّل `motionforge doctor` ثم `scripts/validate-release.sh`.
