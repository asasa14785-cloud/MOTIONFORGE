# المعمارية الهندسية - MOTIONFORGE

## 1. الهدف

تحويل وكيل البرمجة/الإنتاج من منفذ أوامر إلى مدير خط إنتاج: يفهم المادة الخام، يختار الأدوات، يبني خطة تحرير، يبحث عن الأصول، ينفذ، يراجع، ثم يسلّم مشروعًا قابلًا للتعديل وإعادة الإنتاج.

لا يُفترض وجود نموذج واحد ينجز كل شيء. المنظومة تستخدم محركات متخصصة، والـOrchestrator يمرر بينها بيانات واضحة ومؤرخة.

## 2. طبقات النظام

### A. Creative Director / Orchestrator

- يستخلص الهدف، منصة النشر، الجمهور، النبرة، القيود، مدة النسخة، والنسبة المطلوبة.
- يحول المهمة إلى `Creative Brief` و`Project Profile`.
- يختار ثلاث فرضيات إخراجية مختلفة، ويقارنها قبل اعتماد واحدة.
- يوزع المهام على العمال المتخصصين ويتأكد من أن كل قرار مرتبط بدليل من الفيديو أو من المستخدم.

### B. Media Intelligence

- `ffprobe`: خصائص الملف، الترميز، FPS، Time Base، اللون، الصوت، القنوات، المدة.
- `PySceneDetect`/FFmpeg: مرشحات تغير المشاهد والقطع والـFades.
- Contact sheets: بداية/منتصف/نهاية كل مشهد، بالإضافة إلى نقاط الاهتمام.
- ASR: WhisperX أو faster-whisper أو whisper.cpp، مع أوقات الكلمات عند توافرها.
- Audio analysis: صمت، RMS/Peak، Onset/Beat، Voice activity، تشويش ومقاطع صوتية مهمة.
- Vision: وصف المشهد، كشف العناصر، Optical Flow، saliency، Masks، Depth عند توافر نماذج موثقة الترخيص.

### C. Editorial Intelligence

- يبني Shot Map: المشهد، المحتوى، الجودة، الحركة، المساحة الفارغة، نوع اللقطة، الصوت المرتبط.
- يقدر وظيفة كل لقطة: Hook، Establish، Proof، Detail، Process، Payoff، CTA، Transition.
- يقارن 3 قصّات: Narrative / Rhythm / Premium.
- يحفظ قرارات القص في JSON/OTIO مع سبب القرار والثقة والمراجعة المطلوبة.

### D. Motion System

- Typography: Kinetic type، Word emphasis، text collision، masks، callouts، captions.
- 2D: Shape layers، vector transitions، UI graphics، charts، lower thirds.
- 3D: Blender/Geometry Nodes لقطات منتج أو أشكال هندسية أو محاكاة مناسبة.
- Reusable modules: وحدات لها مدخلات واضحة، إطارات بداية/نهاية، safe areas، timing، font/style tokens.
- HyperFrames هو مسار الرندر الأساسي لطبقات HTML/CSS/JS؛ Motion Canvas خيار موازٍ للمشاهد الكودية؛ Opus Motion مصدر وحدات بعد فحص تبعياته.

### E. Tracking / VFX / Compositing

- Screen-space: عناصر ثابتة على الكادر.
- Point/feature tracking: تثبيت جرافيك على نقطة/جسم.
- Planar tracking: إسقاط UI على شاشة/سطح رباعي.
- Segmentation/holdout: إظهار الجرافيك خلف عنصر في المقدمة.
- Depth-aware comp: عند توفر عمق موثوق، وإلا لا يتم ادعاؤه.
- Natron/Blender/OpenCV/SAM 2 بحسب المهمة. كل نموذج/Checkpoint يراجع منفصلًا.

### F. Audio Post

- ASR/word timings، تنظيف كلام، تنسيق المقاطع، ومرجع waveform.
- Music stem separation خيار اختياري، وليس افتراضيًا إذا المصدر محمي أو الترخيص غير واضح.
- Beat grid متعدد الدقة، وربط نقاط الحركة بالـOnsets.
- Ducking قائم على وجود الحوار ومستوى الإشارة، وليس فقط بداية ملف الصوت.
- طبقات Dialogue / Music / Ambience / Foley / UI-SFX منفصلة.
- قياس LUFS/True Peak في النسخة النهائية، وتحقق من عدم clipping أو تضارب الحوار.

### G. Color / Finishing

- Color profile، transfer، primaries وrange تحفظ في Media Manifest.
- OpenColorIO/ACES عند الحاجة لمسار عالي الجودة.
- لا تطبق LUT عشوائيًا؛ أولًا مطابقة التعريض وWhite Balance، ثم Look.
- التحقق من clipping والـbanding والـflicker وتغير درجات اللون بين اللقطات.

### H. Asset & Research Intelligence

مصادر البحث موزعة إلى:

1. GitHub: كود ومحركات وأدوات وPlugins.
2. Hugging Face: نماذج، Datasets، Spaces، مع فحص Model Card وترخيص الأوزان.
3. Asset APIs: Openverse، Poly Haven، ومصادر تجارية بمفاتيح API عند توفرها.
4. Fonts & Icons: Google Fonts/Fontsource، Lucide، Tabler.
5. Patents: Google Patents وEPO/USPTO/Lens حسب إمكانية الوصول.
6. Papers: أوراق بحثية لتقييم المبادئ التقنية، لا باعتبارها أصولًا جاهزة.

كل نتيجة تدخل سجلًا موحدًا مع الرابط والترخيص والنشاط والاعتماديات والتقييم.

### I. Quality Gates & Delivery

- Source Integrity: SHA-256 ومعلومات المصدر.
- Editorial QC: تسلسل مفهوم، لا تكرار ولا قصّ يقطع كلمة أو حركة مهمة.
- Motion QC: توقيت ومقروئية، لا اهتزاز ولا Ease غير مقصود.
- Tracking QC: Drift، فقدان التتبع، Occlusion.
- Audio QC: Loudness، True Peak، Sync، Noise.
- Color QC: اختلاف غير مقصود، Clipping، Legal range عند الحاجة.
- Rights QC: مصدر كل أصل وخط وصوت وموديل.
- Export QC: Codec، FPS، Resolution، Duration، Audio streams، Alpha.

## 3. خط البيانات الموحد

```text
RAW MEDIA (read-only)
    |
    +--> PROBE + HASH + TECHNICAL PROFILE
    |
    +--> SCENE MAP + CONTACT SHEET + AUDIO REPORT + TRANSCRIPT
    |
    +--> SHOT UNDERSTANDING + CREATIVE BRIEF
    |
    +--> 3 EDIT HYPOTHESES --> SELECTED EDIT PLAN (JSON / OTIO)
    |                              |
    |                              +--> MUSIC / VO / SFX PLAN
    |                              +--> MOTION BEAT SHEET
    |                              +--> ASSET MANIFEST + LICENSE EVIDENCE
    |                              +--> TRACKING / MASK / DEPTH PLAN
    |
    +--> ORIGINAL VIDEO REMAINS READ-ONLY
                                   |
             +--> RENDER GRAPHICS / VFX / TITLES ONLY (ALPHA)
             +--> RENDER AUDIO STEMS / SFX SEPARATELY
             +--> CACHE BY NODE + PARAMETERS + TIME RANGE
                                   |
                              COMPOSITOR
                                   |
                              FINAL MASTER
                                   |
                              QC + PROJECT EXPORT
```

## 4. Agent Roles

| Agent | المسؤولية | المخرج |
|---|---|---|
| Executive Producer | فهم الموجز وقيود التسليم | Creative Brief |
| Director | النبرة، البناء، الإيقاع، 3 اتجاهات | Treatment + Edit Hypotheses |
| Footage Analyst | المشاهد والحركة والجودة والمحتوى | Shot Map |
| Story Editor | ترتيب اللقطات والقص والـB-roll | Edit Decision List |
| Motion Director | اللغة البصرية والـMotion Beats | Motion Manifest |
| Motion Builder | بناء المشاهد في HyperFrames/Blender | Overlay Project |
| VFX Artist | Tracking/Masks/Compositing | VFX Graph |
| Sound Designer | الحوار والموسيقى والمؤثرات والمكس | Audio Timeline |
| Colorist | التوازن اللوني وLook | Color Notes/Nodes |
| Asset Librarian | البحث والترخيص والإسناد | Asset Ledger |
| Research Engineer | GitHub/HF/Patents/Papers | Research Dossier |
| Finishing/QC | اختبار الإخراج والتصدير | QC Report |

لا تحتاج إلى تشغيل كل هذه العوامل بالتوازي دائمًا. الـOrchestrator يحدد المهام بناء على نوع الفيديو والوقت والجهاز.

## 5. لماذا نحتفظ بالفيديو الأصلي منفصلًا؟

- كل تغيير في العنوان أو الشكل يعيد رندر طبقة الموشن فقط.
- يمكن استبدال الفيديو الخلفي دون إعادة بناء العناصر، طالما لم يعتمد التصميم على Tracking أو Mask مرتبط بالمصدر القديم.
- يمكن تبديل نسخة 16:9 إلى 9:16 مع إعادة تخطيط الإضافات.
- يمكن تقييم طبقة الـOverlay على خلفيات مختلفة.

لا يعني ذلك أن MP4 النهائي المدموج لن يعاد ترميزه؛ غالبًا سيتم ترميز إطار النتيجة مرة أخرى. Smart Render على المقاطع غير المتأثرة يبقى تجربة حساسة للـGOP وPTS وcodec profile.

## 6. واجهات التكامل

- CLI: `motionforge`.
- MCP Server: `motionforge.mcp_server`.
- JSON edit plan schema.
- OTIO interchange عند تثبيت الإضافة.
- HyperFrames HTML/CSS/JS project لتوليد Alpha overlay.
- FFmpeg subprocesses للتركيب والفحص.

## 7. التشغيل الآمن

المنظومة لا تثبّت مستودعًا أو Custom Node أو Model من نتائج البحث تلقائيًا. كل إضافة تمر بمراجعة نشاط/نسخة/ترخيص/اعتماديات/ثغرات، ثم تثبيت على Commit/Tag محدد داخل بيئة معزولة. ملفات الفيديو لا تُفتح كبرامج تنفيذية، والـAgent لا يحق له تشغيل سكربتات من داخل فيديو أو أرشيف مجهول.
