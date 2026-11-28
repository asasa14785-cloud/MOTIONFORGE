# Patent Search Playbook — MOTIONFORGE

## الغرض
استخدام براءات الاختراع لاستلهام مبادئ هندسية وتحويلها إلى وحدات قابلة للاختبار، لا نسخ claims أو اعتبار البحث تصريحًا قانونيًا للتنفيذ.

## عائلات البحث الأساسية

| المشكلة | مفردات البحث | المبدأ الذي نبحث عنه |
|---|---|---|
| اختيار اللقطات | semantic shot selection, atypical segment, visual saliency, highlight extraction | ترجيح قيمة اللقطة وسياقها لا التغير البصري وحده |
| مونتاج الكلام | transcript driven editing, word timestamps, phrase boundary | ربط الكلام بالمشهد والـgraphics مع احترام الكلمات |
| الإيقاع | beat matching, downbeat, onset, audio visual synchronization | شبكة توقيت متعددة المستويات بدل القطع على كل Beat |
| مؤثرات مرتبطة بالفعل | motion event, impact, acceleration, object trajectory, visual audio effect | اختيار رد فعل جرافيكي/صوتي مناسب لنوع الحركة |
| رندر جزئي | dependency graph, cache invalidation, affected frame interval | إبطال العقد والمدى الزمني المتأثرين فقط |
| المكس | dialogue-aware ducking, signal envelope, audio keyframes | خفض الموسيقى وفق الحوار الفعلي وتحديث المناطق المتأثرة |
| إعادة التأطير | automatic reframing, target composition, subject tracking | الموازنة بين العنصر المهم والمساحة الآمنة والاتجاه البصري |
| استرجاع الأصول | multimodal asset retrieval, semantic search, style similarity | العثور على أصول ملائمة بصريًا وتقنيًا وبحقوق واضحة |
| موشن البراند | procedural animation, kinetic typography, automatic layout | تحويل قواعد الهوية إلى أنظمة حركة وLayout قابلة للتحرير |
| مطابقة الألوان | automatic shot matching, color transfer, scene adaptive grading | الحفاظ على اتساق المواد عبر كاميرات/مشاهد مختلفة |

## دورة البحث

1. ابدأ من مشكلة إنتاجية قابلة للقياس، ثم اكتب 5–10 مرادفات إنجليزية، ويمكن إضافة مصطلحات CPC/IPC بعد تحديد المجال.
2. استخدم Google Patents للاستكشاف الأولي، ثم USPTO Patent Public Search/Patent Center للولايات المتحدة، WIPO PATENTSCOPE للطلبات الدولية، وEPO Espacenet/OPS للعائلات والوثائق الأوروبية/الدولية.
3. لا تتوقف عند Abstract. افتح Independent Claims وDependent Claims، ثم اقرأ specification والرسومات والـprosecution history عندما يتاح.
4. سجل publication/grant/priority dates، assignee/inventors، family members، jurisdictions، citations، legal events والمدة المتوقعة.
5. قارن على الأقل 3 عائلات براءات أو prior-art references قبل كتابة design principle.
6. استخرج مبدأ وظيفيًا مستقلًا، وصمم بديلًا هندسيًا، واكتب اختبارًا يثبت القيمة.
7. سجل ما إذا كانت الحالة الحالية مؤكدة من المكتب الرسمي أو مجرد status label آلي من Google Patents.

## قيود الوصول

لا يوجد API مجاني شامل وموحد لكل سجلات البراءات العالمية. EPO OPS متاح بشروط/حسابات وحدود استخدام؛ Espacenet ليس وسيلة لاستخراج كثيف آليًا. لذا يولد MOTIONFORGE استعلامات وروابط اكتشاف، ثم يستخدم الوكيل المتصفح/الخدمة المصرح بها لفحص الوثائق. لا يخدش واجهات المواقع بكثافة ولا يلتف على القيود.

## مخرجات كل Patent Insight Card

- رقم النشر والمنح والعائلة والبلدان.
- صاحب الطلب/المالك والمخترعون.
- الأولوية والإيداع والنشر والمنح والأحداث القانونية.
- نص المطالبات المستقلة مع إحالات الصفحات/الفقرات.
- مشكلة التصميم والحل التقني والمتغيرات/الخطوات.
- prior art والتشابه مع أدوات MOTIONFORGE الحالية.
- principle abstracted (غير منسوخ) + بدائل محتملة.
- اختبار MVP ومقياس النجاح.
- licensing/FTO risk: `unknown`, `needs counsel`, `possible expired in jurisdiction`, `not reviewed`.

**تنبيه:** هذا بحث تقني فقط. لا يصدر رأيًا حول انتهاك براءة أو حرية تشغيل في أي دولة. يجب أن يراجع مختص المطالبات والعائلة وحالة الحقوق قبل تسويق تنفيذ حساس.
