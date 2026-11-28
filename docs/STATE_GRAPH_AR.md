# State Graph — MOTIONFORGE Production Workflow

ملف `workflow_state.json` يسجل المرحلة الحالية وسجل انتقالات واضحًا. الفكرة أن الوكيل لا يكتفي بتوليد ملفات؛ يجب أن يثبت اجتياز كل بوابة قبل الانتقال التالي.

```text
INGESTED -> ANALYZED -> BRIEFED -> DIRECTION_SELECTED -> EDIT_PLANNED
    -> ASSETS_READY -> MOTION_BUILT -> AUDIO_POSTED -> COLOR_FINISHED
    -> PREVIEW_RENDERED -> QC_REVIEW -> APPROVED -> MASTER_RENDERED -> DELIVERED
                                             |                 
                                             +-> REVISION -----+
```

## البوابات الصارمة

- `INGESTED`: الملف المصدر محفوظ كـRead-only، مع SHA-256 وMedia Probe.
- `ANALYZED`: scene candidates وcontact sheet وaudio report جاهزة؛ التغيرات مرشحة فقط.
- `BRIEFED`: الهدف والجمهور والمنصة والرسالة والقيود والحقائق موثقة.
- `DIRECTION_SELECTED`: تم تقييم ثلاثة اتجاهات إخراجية واختيار واحد.
- `EDIT_PLANNED`: يوجد Edit Plan صالح ومدقق زمنيًا.
- `ASSETS_READY`: يجب تمرير `rights_commercial_ready=True` بعد Rights Check مكتمل. إذا لم توجد أصول خارجية، يُسجل ذلك في الحقوق ثم تمر البوابة.
- `MOTION_BUILT`: Overlay/VFX modules جاهزة وموثقة بالـfallback.
- `AUDIO_POSTED`: الحوار والموسيقى والمؤثرات مفصولة منطقيًا ومكساجها مراجع.
- `COLOR_FINISHED`: المسار اللوني النهائي محدد وتمت مراجعة اللقطات.
- `PREVIEW_RENDERED`: رندر معاينة قابل للمشاهدة والاستماع.
- `QC_REVIEW`: تقرير فني وإبداعي موجود مع timestamps ومشاكل قابلة للتكرار.
- `APPROVED`: لا بد من تمرير `qc_critical_count=0`. إذا كان أكبر من صفر لا يسمح النظام بالاعتماد.
- `REVISION`: يعيد المشروع إلى Preview بعد إصلاح العيوب.
- `MASTER_RENDERED` و`DELIVERED`: التصدير النهائي والتسليم وحفظ manifests.

## أوامر

```bash
motionforge state-show projects/job-001
motionforge state-transition projects/job-001 ANALYZED --actor agent --note "Analysis complete"
motionforge state-transition projects/job-001 ASSETS_READY --rights-commercial-ready --note "Rights ledger passed"
motionforge state-transition projects/job-001 APPROVED --qc-critical-count 0 --note "QC passed"
```

كل انتقال يسجل الوقت والفاعل والملاحظة. مخطط الحالة في النسخة الحالية يفرض الترتيب ويمنع تجاوز بوابة الحقوق والاعتماد؛ لكنه لا يشغّل المراحل بنفسه. الـAgent هو الذي ينفذ المرحلة ثم يثبت المخرجات وينقل الحالة.
