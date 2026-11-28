# تقرير البحث - أدوات ومحركات ومكتبات MOTIONFORGE

**آخر مراجعة:** 28 نوفمبر 2026. الأرقام والخصائص التي تتغير مع الوقت يجب إعادة فحصها من المستودع الرسمي قبل تثبيت إصدار جديد.

## 1. مشهد المشاريع المنافسة/المكملة

### HyperFrames - محرك الإنتاج الأساسي المقترح

الرابط: https://github.com/heygen-com/hyperframes  
الترخيص البرمجي: Apache-2.0 بحسب README في تاريخ البحث.  
الوظيفة: HTML/CSS/JavaScript مع أنظمة توقيت ومزامنة seekable، ويدعم MP4 وMOV وWebM Alpha وPNG sequence وGIF. وثائق CLI تعرض `lint` و`check` و`render`.  
لماذا نعتمده: اللغة التي يفهمها Coding Agent أصلًا، مع فصل المشاهد وطبقات الجرافيك.  
ما لا يفعله وحده: لا يتخذ قرارات إخراجية ولا ينظف الصوت ولا يضمن صحة الأصول.

### OpenTimelineIO - طبقة تبادل المونتاج

الرابط: https://github.com/AcademySoftwareFoundation/OpenTimelineIO  
الترخيص: Apache-2.0.  
الوظيفة: API وصيغة EDL حديثة تشمل Tracks وClips وTiming وTransitions وMarkers وMetadata، مع Adapters لبرامج أخرى. لا يحتوي الوسائط نفسها.  
القرار: اعتماد صيغة داخلية JSON + OTIO للتبادل.

### PySceneDetect - خريطة القطوع

الرابط: https://github.com/Breakthrough/PySceneDetect  
الترخيص: BSD-3-Clause.  
الإصدار الظاهر في وثائقه وقت البحث: 0.7.3 بتاريخ 8 نوفمبر 2026. يتضمن Adaptive/Content/Hash/Histogram/Threshold detectors ويحفظ EDL/OTIO/FCP.  
القرار: اعتماد كاشف مرشح، مع إبقاء مراجعة بشرية/وكيل بصري؛ النص الضخم أو تغيير الإضاءة قد ينتج تغيرًا ليس Cut حقيقيًا.

### FFmpeg - طبقة الوسائط النهائية

الرابط: https://github.com/FFmpeg/FFmpeg  
الوظيفة: probe/decode/encode/remux/audio filters/alpha compositing/segments.  
القرار: أداة محورية، لكن يجب فحص إعداد الـbuild؛ مكتبات/إضافات معينة قد تفرض GPL أو تراخيص Nonfree.

### MakeMyClip Editor

الرابط: https://github.com/MakeMyClip/editor  
الترخيص المعلن للمصدر: MIT.  
الوظيفة: محرر محلي مدفوع بالوكيل، MCP وCLI، قص بالصمت/النص والتصدير إلى NLEs.  
القرار: دراسة كواجهة/محول مونتاج لا كنواة وحيدة. ملاحظات README تفصل تراخيص `ffmpeg-static` المضمّنة حسب البنية؛ نفضل System FFmpeg بعد فحصه.

### Agentic Video Editor

الرابط: https://github.com/paulduplessis/agentic-video-editor  
الوظيفة: مسار خطّي يعالج الكلام، الصمت، waveform، Beat sheet، Graphics، ثم التسليم إلى Premiere/الرندر.  
القرار: دراسة طريقة تقسيم المهام وإعادة تشغيلها.

### Opus Motion Library

الرابط: https://github.com/GovinduSasanka/opus-motion-library  
المستودع يذكر أكثر من 600 Motion، وقرابة 97 انتقالًا، و148 Style في نسخة البحث.  
الترخيص: MIT لكود المكتبة بحسب المستودع؛ Remotion المستخدم في مسار التنفيذ له ترخيص منفصل.  
القرار: استخراج وحدات محددة بعد مراجعة التبعيات، لا تحميل كل شيء بلا انتقاء.

### Natron

الرابط: https://github.com/NatronGitHub/Natron  
الترخيص: GPL-2.0.  
الوظيفة: Node Compositing، Roto، Tracking، Curves، Python scripting وBatch Rendering.  
القرار: تطبيق خارجي اختياري للقطات التي تحتاج Compositing حقيقيًا. عدم دمج كود GPL داخل الحزمة دون مراجعة أثر الترخيص.

### SAM 2

الرابط: https://github.com/facebookresearch/sam2  
الترخيص: Apache-2.0 للكود بالمستودع؛ تظل شروط Checkpoint/Model Card/Dataset مطلوبة.  
الوظيفة: Promptable image/video segmentation مع ذاكرة زمنية.  
القرار: اختياري للـHoldout Masks وObject isolation، لا يعوض Roto يدويًا في الحواف الصعبة.

### WhisperX

الرابط: https://github.com/m-bain/whisperX  
الترخيص: BSD-2-Clause.  
الوظيفة: ASR مع Word-level timestamps وخيار Diarization.  
القرار: طبقة كلام متقدمة؛ راجع نماذج المحاذاة والتعرف ومتطلبات pyannote على حدة.

### OpenColorIO

الرابط: https://github.com/AcademySoftwareFoundation/OpenColorIO  
الترخيص: BSD-3-Clause.  
الوظيفة: Color Management متسق، متوافق مع ACES، مهم عندما تحتوي المواد على Log/RAW أو مصادر متعددة.

### Model Context Protocol Python SDK

الرابط: https://github.com/modelcontextprotocol/python-sdk  
الترخيص: MIT.  
الوظيفة: تعريض أدوات محلية إلى Coding Agents عبر MCP (stdio/Streamable HTTP/SSE).  
القرار: واجهة التكامل للوكيل، لا نعتمد على Agent API واحد.

### منصات مستودعات إضافية

- GitLab API: البحث عن المشاريع العامة وآخر نشاط والترخيص عندما يكون ضمن بيانات الاستجابة.
- Codeberg/Gitea API: البحث عن المستودعات العامة؛ قد لا تظهر معلومات الترخيص في استجابة البحث، لذلك يجب فتح ملفات المشروع والتحقق منها.
- فحص GitHub `inspect-github`: يجلب بيانات المستودع وشجرة الملفات ومؤشرات الاختبارات وCI والوثائق دون Clone أو تنفيذ. هذه مؤشرات أولية وليست إثبات جودة أو أمان.

## 2. بحث النماذج

مصدر الفهرسة: https://huggingface.co/docs/huggingface_hub/main/en/guides/search

المنظومة تبحث في Models وDatasets وSpaces. لا تتعامل مع `likes` أو `downloads` كدليل جودة. يجب فتح Model Card، وفحص:

- License للـweights بشكل مستقل عن الكود.
- Dataset licensing وconsent/provenance.
- الاستخدام التجاري/القيود/إعادة التوزيع.
- VRAM/RAM وحجم checkpoint.
- Supported inference code / CUDA / Python versions.
- آخر تحديثات، Issues، benchmark reproducibility.
- هل ينتج ملفات قابلة للتحرير أو مجرد فيديو مولّد غير قابل للتعديل؟

مرشحات البحث المقترحة: video understanding، temporal localization، optical flow، segmentation، depth estimation، OCR، speech enhancement، source separation، voice activity، audio tagging، image aesthetics.

## 3. مكتبات الأصول

### Poly Haven

https://polyhaven.com/our-api وhttps://polyhaven.com/license  
الصفحة الرسمية المؤرخة 18 يوليو 2026 تذكر أن API متاح للاستخدام التجاري بلا مفتاح للمسارات العامة، وأن الأصول CC0. استخدام Live API داخل منتج/خدمة يستلزم إظهار نسبة واضحة إلى Poly Haven، وUser-Agent فريد.  
القرار: مصدر مفضل لخامات وHDRI ونماذج 3D غير بشرية عند الحاجة.

### Openverse

https://api.openverse.org/v1/  
محرك بحث لوسائط مفتوحة الترخيص. نتائج البحث ليست تصريحًا موحدًا؛ يجب مراجعة صفحة المصدر ورخصة كل عنصر على حدة، وخاصة CC-BY/CC-BY-SA والمتطلبات التجارية/المشتقات.

### Freesound

https://freesound.org/docs/api/terms_of_use.html  
شروط API الرسمية تنص أن استخدام API المجاني لغير الأغراض التجارية؛ الاستخدام التجاري يتطلب التواصل لخيارات ترخيص. لذلك يمنع النظام استخدام API في حملات تجارية دون الإذن المناسب حتى لو ظهرت أصوات CC0 في نتائج البحث.

### الخطوط والأيقونات

- Google Fonts / Fontsource: يجب الاحتفاظ برخصة كل عائلة خط، وغالبًا OFL لكنها ليست افتراضًا لكل خط.
- Lucide: ISC بحسب المستودع الرسمي.
- Tabler Icons: MIT بحسب المستودع الرسمي.

### مصادر أخرى

Pexels وPixabay يملكان API بحث؛ أضيفت لهما محولات اختيارية تعتمد مفاتيح API ولا تنزّل الأصول تلقائيًا. Pexels يطلب إظهار رابط بارز للمصدر ويفضل ذكر المصور عند الإمكان، لكن إصدار مفاتيح جديدة كان متوقفًا بتاريخ 28 نوفمبر 2026. Pixabay يطلب إظهار المصدر ويشترط تخزين نتائج API لمدة 24 ساعة، ويمنع التنزيلات الآلية الجماعية؛ لذلك تستخدم المنظومة Cache 24 ساعة وتمنع التنزيل التلقائي. تبقى مراجعة رخصة/شروط كل أصل مطلوبة. Mixkit له شروط لكل فئة، ولا يوجد Scraping جماعي. Sketchfab/مستودعات 3D العامة: ترخيص كل Asset فردي.

## 4. استراتيجية الدمج

1. لا نعمل Fork لكل مشروع. نعتمد محركات أساسية قليلة ونستخدم باقي الأدوات عبر Adapter/CLI/MCP.
2. نبدأ بـHyperFrames + FFmpeg + PySceneDetect + OpenTimelineIO + OpenCV + WhisperX (اختياري).
3. نضيف SAM 2 وNatron/Blender فقط عندما تثبت Shot Analysis الحاجة إليها.
4. نستخدم Openverse وPoly Haven كبحث أصول، مع سجل حقوق.
5. ندرس Opus Motion ككتالوج Modules لا كاعتماد شامل دون تحليل Remotion.
6. نستبعد الموارد غير المرخصة أو غير الملائمة تجاريًا من خط الإنتاج الافتراضي.

## 5. كيف نقيس التقدم؟

- زمن التحليل حتى أول Contact Sheet.
- نسبة Scene Cuts الصحيحة من مراجعة عينة.
- نسبة الكلمات التي تحتفظ بتوقيتها بعد القص.
- Drift في Tracking على نقاط مرجعية.
- نسبة اللقطات التي تحتاج تعديلًا يدويًا.
- زمن إعادة رندر عنصر Motion واحد بعد تغيير نصه.
- نسبة الأصول ذات مصدر/ترخيص مكتمل.
- فشل QC لكل دقيقة فيديو.
- تقييم إخراجي مستقل لثلاثة Cut Hypotheses، وليس قياسًا بعدد المؤثرات.
