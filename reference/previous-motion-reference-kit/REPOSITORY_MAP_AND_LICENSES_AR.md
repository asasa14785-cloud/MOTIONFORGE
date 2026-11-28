# خريطة المستودعات وملاحظات الترخيص

| المستودع | استخدامه المقترح | ملاحظة الترخيص |
|---|---|---|
| https://github.com/Breakthrough/PySceneDetect | تحديد المشاهد والقطوع وبناء Shot Map | BSD-3-Clause |
| https://github.com/FFmpeg/FFmpeg | استخراج الفريمات وAlpha Compositing وإخراج النسخة النهائية | تحقق من تراخيص الـbuild والـcodecs التي توزعها |
| https://github.com/AcademySoftwareFoundation/OpenTimelineIO | تمثيل Timeline وتبادل المقاطع والعلامات والانتقالات | ليس محرك رندر ولا يحمل محتوى الفيديو نفسه |
| https://github.com/GovinduSasanka/opus-motion-library | اختيار وحدات Typography/UI/Lower Third/Transitions | كود المكتبة MIT؛ لكنها تستخدم Remotion كطبقة رندر لها ترخيص مستقل |
| https://github.com/remotion-dev/remotion | بناء مكونات موشن بـReact وإخراج Alpha | شروط Remotion تختلف حسب عدد الفريق واستخدام الأتمتة/المنتج |
| https://github.com/NatronGitHub/Natron | Compositing، Roto، Tracking، Curve Editor وBatch Rendering | GPL-2.0؛ راجع شروط التوزيع إن كنت ستضمّنه أو تعيد توزيعه |
| https://github.com/opencv/opencv | Feature/Point tracking وOptical Flow وبعض Object Tracking | إصدارات OpenCV 4.5.0+ Apache-2.0 |
| https://github.com/facebookresearch/sam2 | بناء/تمديد Object Masks عبر فيديو واستخدامها كـHoldout Matte | README يذكر Apache-2.0 للكود والـCheckpoints |
| https://github.com/facebookresearch/co-tracker | Point tracking كثيف/متعدد؛ خيار بحثي | أغلب المستودع CC-BY-NC؛ لا تعتمد عليه لمسار تجاري افتراضيًا |
| https://github.com/wonderunit/storyboarder | تخطيط المشاهد والـAnimatic واللوحات ذات التوقيت والملاحظات | أداة Storyboard وليست محرّك رندر أو Compositor |

## التوصية العملية

**مسار تجاري مبدئي منخفض التعقيد:** FFmpeg + OpenTimelineIO + OpenCV + Opus Motion components + Remotion حسب أهلية الترخيص. عند الحاجة إلى Roto/Node Compositing استخدم Natron مع مراجعة ترخيص التوزيع. SAM 2 مفيد للماسكات إذا كان الجهاز قادرًا على تشغيله. استبعد CoTracker من المنتج التجاري ما لم تحصل على إذن/ترخيص مناسب.
