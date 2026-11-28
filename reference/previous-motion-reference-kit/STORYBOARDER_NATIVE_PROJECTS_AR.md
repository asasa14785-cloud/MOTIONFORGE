# مشاريع Storyboarder الأصلية

الحزمة تحتوي على خمسة مشاريع `.storyboarder`، بإجمالي 48 لوحة منفصلة:

| المجلد | عدد اللوحات | الاستخدام |
|---|---:|---|
| `01_Kinetic_Type_System` | 9 | حركات التايبوجرافي الرئيسية |
| `02_Transition_Grammar` | 9 | انتقالات بين المشاهد |
| `03_Editorial_UI_Overlays` | 9 | كروت الرسائل والعناوين والعدادات |
| `04_Tracking_Compositing` | 9 | تتبع/تثبيت/إخفاء جزئي/Alpha |
| `05_Reference_Graphics_Only` | 12 | تسلسل إيقاع الفيديو المرجعي بعد إزالة أي محتوى بشري |

كل ملف `.storyboarder` عبارة عن JSON نصي يربط كل لوحة بصورة PNG ووقت بداية ومدة وAction وNotes. الحقول الأساسية مطابقة للبنية الظاهرة في مثال المشروع العام المنشور من Wonder Unit (`version`, `aspectRatio`, `fps`, `defaultBoardTiming`, `boards`).

**طريقة الفتح:** من Storyboarder اختر Open، ثم اختر ملف `.storyboarder` داخل المجلد المطلوب. لا تنقل ملف المشروع بعيدًا عن صور `board-*.png` الموجودة بجواره.

**تحذير وظيفي:** هذه المشاريع تخطيط بصري وAnimatic؛ لا تنتج ملفات فيديو Alpha ولا تنفذ Tracking. رندر الجرافيك وتنفيذه يتم في Remotion/After Effects/Natron، ثم FFmpeg لدمجه.

**التحقق:** تم التحقق من JSON وتطابق كل `url` مع ملف PNG موجود. لم يتم اختبار فتحه داخل تطبيق Storyboarder نفسه في هذه الجلسة.
