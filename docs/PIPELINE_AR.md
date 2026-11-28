# مسار الإنتاج - من الفيديو الخام إلى التسليم

## A. إنشاء المشروع وفحص الخام

```bash
motionforge doctor
motionforge analyze input.mp4 --out projects/job-001 --sample-interval 1.5
motionforge motion-analysis input.mp4 --out projects/job-001/analysis/motion.json
motionforge beat-analysis input.mp4 --out projects/job-001/analysis/beats.json
motionforge transcribe input.mp4 --out-dir projects/job-001/analysis/transcript --language ar
```

- التحليل الأساسي يعتمد FFprobe وFFmpeg ويعمل دون GPU.
- `motion-analysis` يحتاج OpenCV وNumPy، ويقيس حركة عامة بين الفريمات ولا يتتبع جسمًا بعينه.
- `beat-analysis` يحتاج librosa؛ نتائجه مرشحة وليست نقاط قطع إجبارية.
- `transcribe` يحتاج تثبيت WhisperX منفصلًا ونموذجًا متوافقًا؛ راجع تراخيص الأوزان وVRAM.

## B. الاستيعاب الإخراجي

على الوكيل قراءة `project.json` و`analysis/contact_sheet.jpg` و`analysis/scene_candidates.json` و`analysis/audio_report.json`، وأي تقارير transcript/motion/beats متاحة. يجب مراجعة الفيديو كاملًا أو مقاطع كثيفة عند اللقطات الحرجة؛ Contact sheet وحدها لا تكفي.

ثم يكتب `creative_brief.json` ويقترح ثلاثة اتجاهات تحريرية مختلفة على الأقل للمشاريع المهمة، ويشرح سبب اختيار اتجاه واحد.

## C. تحرير القصة والإيقاع

- استخدم Transcript بحدود الكلمات عند توافره؛ لا تقطع كلمة أو نفسًا أو فكرة.
- استخدم onset وbeat كإشارة واحدة فقط، مع اكتمال الفعل البصري ووضوح المعنى.
- احتفظ بـhandles قبل وبعد كل cut لتجنب القطع الحاد غير المقصود.
- افصل Primary Narrative عن B-roll وInsert shots وOverlays.
- أضف markers لأفضل hooks وproof وturning points وCTA.
- لا تضف مؤثرًا لا يشرح المعلومة أو يضاعف الإحساس أو ينظم الإيقاع.

## D. تصميم الموشن والـVFX

كل وحدة Motion توصف ببيانات قابلة للتعديل: `module_id`, `start`, `duration`, `entry`, `hold`, `exit`, `anchor`, `safe_area`, `color_tokens`, `font`, `source_text`, `track_reference`, `mask_reference`, `alpha_output`.

مستويات ربط الجرافيك:

1. **Screen-space:** عناوين وأرقام وواجهات ثابتة نسبيًا على الشاشة.
2. **Planar/object tracking:** تثبيت الجرافيك على سطح أو نقطة/جسم عند توفر tracker موثوق.
3. **Occlusion/roto:** فصل ما أمام الجرافيك وما خلفه باستخدام mask/roto؛ يتطلب مراجعة الحواف.

لا تدّعِ وجود object tracking أو SAM2 segmentation إن لم يتم تشغيل المحرك فعليًا. سجل confidence والـfallback لكل لقطة.

## E. الرندر المنفصل

```bash
motionforge build-overlay projects/job-001/plans/edit_plan.json --out projects/job-001/motion_overlay
cd projects/job-001/motion_overlay
npm install
npm exec -- hyperframes lint
npm exec -- hyperframes inspect --json
npm exec -- hyperframes render --format webm --fps 24 --output ../renders/overlays/motion.webm
cd ../../..
motionforge composite input.mp4 projects/job-001/renders/overlays/motion.webm --out projects/job-001/renders/final/master.mp4
```

الفيديو الأساسي لا يعاد بناؤه أثناء توليد الـOverlay. لكن MP4 النهائي المدمج غالبًا يعاد ترميزه كإطار مركب. للحفاظ على أجزاء غير متأثرة نحتاج segment-safe smart render مع keyframe alignment وتوحيد timestamps والصوت؛ لا تعتبر هذه الميزة مفعلة بمجرد وجود cache manifest.

## F. الصوت واللون

- افصل dialogue وmusic وeffects وambience إلى buses أو stems عندما تسمح المادة.
- استخدم loudness measurement مناسبًا للمواصفات (مثل EBU R128 عبر FFmpeg ebur128) وtrue-peak check قبل التسليم.
- الـducking يعتمد dialogue activity؛ لا يخفض الموسيقى خلال كل صوت بشري أو خلال الصمت تلقائيًا.
- استخدم Color Management واضحًا (input transform / working space / output transform)؛ لا تطبق LUT عشوائيًا على كل الملفات.
- راجع clipping وblack crush وhighlight rolloff وskin/product color وchroma subsampling وbanding.

## G. QC والتسليم

أنشئ `edit_plan.json` و`timeline.otio` إن أمكن، و`creative_brief.json` وcontact sheets، وmaster وsocial aspect-ratio versions، و`rights_ledger.json`، و`render_manifest.json` و`qc.json` و`tool_versions.json`.

بوابات الجودة: continuity، story clarity، pacing، focus، graphics safe zones، text legibility، tracking drift، roto edge artifacts، audio sync، integrated loudness/true peak، color consistency، export profile، rights/provenance.
