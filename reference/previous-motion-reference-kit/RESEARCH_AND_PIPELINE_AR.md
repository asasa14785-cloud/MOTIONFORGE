# تقرير البحث والهندسة - Motion Reference Extraction

## 1. ما الذي تم استخراجه من الفيديو؟

الفيديو المرجعي قصير (36.5s / 24fps) ويستخدم تحريرًا قائمًا على تغير كثيف في التايبوجرافي فوق لقطات مختلفة، مع فواصل جرافيكية كاملة. النبرة الأساسية تحريرية/مجلاتية أكثر من كونها 3D Fantasy: كلمات ضخمة، قصّ على حدود الكادر، تداخل أحجام، انحراف زاوية، ألوان قوية، وتعليقات/بيانات مصغرة.

### خريطة الإيقاع - 12 مجموعات

| التوقيت | النمط المستخرج | تحويله إلى Module قابل لإعادة الاستخدام |
|---|---|---|
| 00.0-02.8 | حقل تايبوجرافي ضخم ومائل | Type Slam + Edge Crop + Diagonal Panel |
| 02.8-04.7 | كلمات صغيرة متحركة حول عنصر مركزي | Staggered Words + Word Echo |
| 04.7-07.1 | فاصل أحمر/أصفر عالي التباين | Color Card Snap + Impact Hold |
| 07.1-10.1 | كلمات حمراء كبيرة فوق كلمات بيضاء | Type Collision + Rotated Phrase |
| 10.1-12.0 | كروت رسائل وتعليقات | Comment Stack + Micro Annotation |
| 12.0-14.3 | كلمة ضخمة تستحوذ على الكادر | Type Scale Wipe |
| 14.3-16.7 | أرقام/تقويم/عنوان عمودي | Date Number Card + Edge Crop |
| 16.7-20.2 | جمل ثانوية وكلمة بارزة في مستوى أمامي | Word Highlight + Side Metadata |
| 20.2-23.3 | كلمة حمراء ضخمة مع كتابة ثانوية | Type Collision + Lower Third |
| 23.3-27.1 | رسائل/تعليقات مع Keyword كبير | Comment Stack + Type Slam |
| 27.1-32.5 | جملة/كلمة قوية تنتقل إلى لوحة هادئة | Masked Reveal + Impact Hold |
| 32.5-36.5 | نهاية بسيطة/شريط بحث أو Handle | Editable End Slate |

### 19 نقاط تغير مرشحة

تم استخدام FFmpeg `scene` metadata بعتبة 0.25 على النسخة المرفوعة. النقاط الزمنية الناتجة بالثواني:

`0.875, 2.792, 3.833, 4.708, 5.708, 7.083, 10.167, 11.875, 14.333, 16.667, 18.458, 20.250, 21.875, 23.292, 24.667, 27.167, 29.000, 30.417, 32.500`

هذه **نقاط تغير مرشحة** لا تعني أن كل واحدة قطع كاميرا. تغيّر النص أو اللون الكبير قد يرفع Scene Score أيضًا؛ لذلك يجب مراجعة الفريمات يدويًا قبل عمل Timeline نهائي.

## 2. معمارية النظام المقترحة

```text
SOURCE VIDEO (read-only)
        |
        +--> PROBE + SCENE MAP + CONTACT SHEET
        |
        +--> MOTION PLAN (JSON / OTIO)
                  |
                  +--> TYPOGRAPHY MODULES
                  +--> TRANSITION MODULES
                  +--> EDITORIAL UI MODULES
                  +--> TRACKED / MASKED MODULES
                            |
                            v
                 OVERLAY-ONLY RENDER
                 ProRes 4444 / WebM Alpha / PNG
                            |
SOURCE VIDEO ---------------+----> COMPOSITOR ----> FINAL VIDEO
```

### لماذا هذا أفضل؟

- الفيديو الأساسي لا يدخل محرك الأنيميشن ولا يتغير أثناء بناء الحركة.
- كل عنصر إضافي يمكن إعادة رندره وحده إذا تغيّر النص أو اللون أو التوقيت.
- كل وحدة لها `start`, `duration`, `z_index`, `anchor_mode`, `safe_area`, `alpha_mode`.
- يمكن تبديل الخلفية لاحقًا دون إعادة تصميم الوحدات، بشرط مراجعة المقاسات والـTracking.
- يحافظ النظام على Aspect Ratio الأصلي بدل فرض 16:9؛ الفيديو المرجعي الحالي 4:3، لذلك التصميم يستخدم إحداثيات نسبية.

## 3. ثلاثة مسارات رندر

### A. Overlay-only - المسار الموصى به

تُرندر الحركات فقط على خلفية شفافة. الأفضل للأصول التي ستعاد استخدامها، وللتعديل السريع. استخدم ProRes 4444 بعمق Alpha أعلى للمونتاج أو WebM Alpha للمعاينة/التوزيع عند توافق الأدوات، أو PNG sequence عندما تحتاج تحكمًا فريمًا بفريم.

### B. Overlay segments - رندر الفترات النشطة فقط

إذا كان الجرافيك يظهر في 00:02-00:04 ثم 00:12-00:15، لا يلزم إخراج فيديو Overlay ممتد طوال مدة الفيلم. يمكن إنتاج مقطعين شفافين مع Timecode/Offset واضح، ثم ترك المساحات الأخرى بلا ملفات Overlay. هذا يقلل الرندر والحجم، لكنه يتطلب إدارة سليمة للتوقيت ومعدل الإطارات.

### C. Smart Render - وضع متقدم اختياري

يمكن تقسيم الفيديو إلى مقاطع: المقاطع التي لا تحتوي على أي جرافيك تُنسخ Stream Copy، والمقاطع التي تحتوي على جرافيك يعاد ترميزها بعد Compositing. بعد ذلك تُجمع المقاطع. هذا يتطلب:

- حدود تقسيم آمنة عند Keyframes/GOP.
- تطابق Codec/Pixel Format/Time Base/Profile/Audio layout.
- معالجة دقيقة للـPTS وB-frames وClosed GOP.
- اختبار عدم وجود فريمات مفقودة أو مكررة أو صوت خارج المزامنة.

لا أعد أن Smart Render سيعمل مع كل MP4 أو كل ترميز؛ كثيرًا ما يكون Overlay-only + تصدير نهائي واحد أكثر موثوقية.

## 4. التتبع والدمج - مستويات مختلفة

| المستوى | ماذا يفعل؟ | متى نستخدمه؟ | المقترح |
|---|---|---|---|
| Screen-space | يثبت الكلام على الشاشة | عناوين، كلمات ضخمة، Captions | Remotion/GSAP أو Opus |
| Point tracking | يتبع نقطة/عنصرًا عبر الزمن | Callout مرتبط بمنتج أو زاوية | OpenCV أو Natron |
| Planar tracking | يربط التصميم بسطح رباعي | شاشة، لوحة، باب، عبوة مسطحة | Natron / Homography |
| Roto / Occlusion | يجعل العنصر الأمامي يحجب الجرافيك | كتابة خلف منتج يتحرك | SAM 2 + تصحيح يدوي، أو Roto في Natron |

لا تجعل كل لقطات الإعلان Tracking؛ غالبية الحركات المرجعية Screen-space وتنجح دون تتبع. استخدم التتبع فقط عندما تكون هناك فائدة واضحة.

## 5. المستودعات - ما الذي يخدم كل مرحلة؟

### PySceneDetect

https://github.com/Breakthrough/PySceneDetect  
للكشف عن القطوع والـFades، تقسيم الفيديو، حفظ إطارات من المشاهد، وإخراج Scene List. ترخيصه BSD-3-Clause. استخدمه لبداية الـShot Map، وليس لتحليل حركة الخط/النص.

### FFmpeg

https://github.com/FFmpeg/FFmpeg  
للقراءة الفنية، استخراج الإطارات، Alpha overlay، تحويل/دمج ملفات الشفافية، قص الفترات، وإخراج النسخة المركبة. فلتر `overlay` يقبل فيديو أساسيًا وطبقة فوقه ويدعم تعيين Alpha mode straight/premultiplied/auto.

### OpenTimelineIO

https://github.com/AcademySoftwareFoundation/OpenTimelineIO  
صيغة/API لتبادل بيانات المونتاج: Clips, Tracks, Transitions, Markers, Metadata. لا يحتوي على الفيديو/الصوت نفسه ولا يقوم بالرندر؛ هو وصف للـTimeline مع مراجع إلى الملفات.

### Opus Motion Library

https://github.com/GovinduSasanka/opus-motion-library  
مكتبة MIT كبيرة للحركات المعيارية: عناوين، Kinetic Type، Lower Thirds، Charts، UI وTransitions. استخدم عائلات Typography وUI وTransitions فقط، وتجاهل الشخصيات/الأصول التي لا تناسب اتجاه هذا المشروع. المكتبة نفسها MIT لكن تشغيلها عبر Remotion يخضع لترخيص Remotion المنفصل.

### Remotion

https://github.com/remotion-dev/remotion  
محرك لبناء المشاهد عبر React وإنتاج فيديو من مكونات قابلة للبرمجة. يوثق إخراج فيديو شفاف بصيغة ProRes 4444 أو WebM مع Alpha. راجع الترخيص حسب حجم الفريق ونوع التشغيل، خصوصًا لو تحول النظام إلى خدمة رندر آلية لعملاء.

### Natron

https://github.com/NatronGitHub/Natron  
Compositor عقدي مفتوح المصدر: Tracking وRoto وKeyframes وCurve Editor وCommand-line rendering وPython scripting. قوي للمشاهد التي تحتاج Matte/Depth/Compositing يدوي. ترخيص المشروع GPL-2.0؛ راجع شروط التوزيع إذا كنت ستدمج Natron أو تعيد توزيعه مع برنامجك.

### OpenCV

https://github.com/opencv/opencv  
مكتبة رؤية حاسوبية؛ الإصدارات 4.5.0 وما بعدها مرخصة Apache-2.0. مناسبة لـFeature Tracking وOptical Flow وبعض أنواع Object Tracking. لا تعتمد على Tracker واحد في كل اللقطات؛ يجب تقييم الانجراف والـOcclusion.

### SAM 2

https://github.com/facebookresearch/sam2  
يدعم Segmentation للصورة والفيديو مع تتبع الماسك عبر الإطارات، ومكونات المشروع والـCheckpoints تحت Apache-2.0 وفق README. نستخدمه لإنشاء Holdout matte للأجسام غير البشرية، مع تصحيح الحواف يدويًا عندما تتغير الإضاءة أو يحدث Motion Blur.

### CoTracker - ملاحظة الترخيص

https://github.com/facebookresearch/co-tracker  
تقنيًا قوي لتتبع أي نقطة/مجموعة نقاط عبر الفيديو، لكن README يذكر أن الجزء الأكبر من المستودع CC-BY-NC؛ لذلك لا يُعتمد عليه في الإنتاج التجاري دون إذن أو مراجعة الترخيص. يمكن دراسة المفهوم أو اختيار الأجزاء المسموح بها، لكن خط الإنتاج التجاري المقترح يعتمد على OpenCV/Natron/SAM 2.

## 6. ملفات Alpha الموصى بها

- **ProRes 4444 MOV:** Master شفاف عالي الجودة لمشاريع الفيديو، مع إعدادات Alpha مناسبة.
- **WebM VP9 Alpha:** معاينة/تسليم خفيف عند دعم التطبيق المستهلك للشفافية.
- **PNG sequence:** أكثر خيار واضح للتحكم في كل فريم، لكنه كبير الحجم ويتطلب إدارة تسلسل فريمات.

### FFmpeg compositing مثال

```bash
ffmpeg -i source.mp4 -i overlay_alpha.mov \
  -filter_complex "[0:v][1:v]overlay=shortest=1:format=auto[v]" \
  -map "[v]" -map 0:a? \
  -c:v libx264 -crf 18 -preset medium -c:a copy \
  final_composite.mp4
```

يجب أن تكون طبقة الـOverlay على نفس FPS والـCanvas/Resolution، أو يتم ضبطها قبل الدمج. راجع Alpha mode لأن straight وpremultiplied غير متطابقين وقد ينتجان حوافًا داكنة إذا عوملا خطأ.

## 7. معايير الجودة

1. لا يظهر أي جرافيك على Cut غير مقصود أو فوق عنصر مهم.
2. تظل الكلمات قابلة للقراءة على الأقل خلال Hold كافٍ.
3. لا توجد قفزات في الـTracking أو انزلاق ملحوظ على السطح.
4. لا تتغير الإطارات الأصلية خارج مناطق/زمن الجرافيك إلا بسبب ترميز النسخة النهائية.
5. لا توجد حواف سوداء أو هالات بسبب Alpha premultiplication.
6. كل الوحدات تعمل على 4:3 و16:9 و9:16 بإحداثيات نسبية، مع إعادة ترتيب/تخطيط عند الحاجة.
7. لكل وحدة نسخة Static Preview قبل رندر الحركة.
8. جميع مصادر الخطوط/الأصوات/الأيقونات لها ترخيص واضح قبل الاستخدام التجاري.
