# خارطة الطريق - MOTIONFORGE

## موجود ويعمل في النسخة 0.1.0

- Media probe عبر FFprobe.
- Contact sheet عبر FFmpeg + Pillow.
- مرشحات تغير المشهد عبر FFmpeg scene score.
- تحليل صمت ومستوى صوت بدائي (ليس LUFS).
- مشروع منظم وقراءة source-only مع SHA-256.
- خطة تحرير JSON والتحقق من التوقيتات وحالات تراخيص الأصول.
- HyperFrames overlay project generator، ورندر/تركيب Alpha adapter.
- فهرسة بحث GitHub وHugging Face وOpenverse وPoly Haven، ومولد بحث Google Patents.
- MCP Server اختياري.
- Content/dependency fingerprint cache manifest مع invalidation downstream.
- وحدات اختيارية لتحليل optical flow العام، إيقاع الموسيقى، واستدعاء WhisperX.
- Profile-aware Shot Utility Scoring وDiverse Shot Shortlisting.
- Rhythm Candidate Ranking يجمع Beat وحدود الكلام والقمم البصرية ومخاطر الاستمرارية.
- بحث متوازٍ في GitHub وGitLab وCodeberg وHugging Face وarXiv وOpenverse وPoly Haven وPexels وPixabay، مع روابط اكتشاف براءات.
- GitHub Actions أسبوعي لإنتاج snapshots للبحث في مصادر عامة.
- فحص GitHub repository metadata/tree لاستخراج مؤشرات CI/tests/docs دون Clone.
- Rights Ledger schema مستقل للأصول والأوزان والـdatasets والخطوط والصوت.
- GitHub CI على Python 3.11/3.12/3.13، و29 اختبارًا آليًا ناجحًا في التحقق المحلي.
- State Graph ببوابات الحقوق وجودة الإخراج ومراحل المراجعة والاعتماد.
- حقوق أصول موسعة، ومحولات بحث Pexels/Pixabay الاختيارية مع سياسات التخزين والاستخدام.
- خوارزميتا Profile-aware Shot Utility Scoring وRhythm Candidate Ranking مع اختبارات مستقلة.

## مرحلة 1 - تحرير ذكي موثوق

- WhisperX/faster-whisper adapter مع word-level alignment وspeaker metadata.
- PySceneDetect multi-detector + action-boundary heuristics.
- OpenCV optical flow / homography / object/planar tracking metrics.
- Librosa beat grid + transient detection.
- Automated visual/audio model integration لإنتاج إشارات Shot Intelligence؛ الـScorer الحالي ينتظر إشارات مُحللة من الوكيل/الموديل.

## مرحلة 2 - Motion/VFX Production

- Motion module schema/registry مع import adapters لمكتبات Opus وRemotion وRive وLottie.
- Motion event coupler وtranscript-to-graphics bridge.
- SAM 2 segmentation وmask quality checks.
- Natron/Blender/ComfyUI adapters في بيئات منفصلة مع سجل نسخ وتراخيص.
- Tracking-assisted overlay وdepth-aware type وroto/occlusion.

## مرحلة 3 - Sound + Color + Mastering

- Dialogue/music/effects separation (model licensing separately checked).
- Dialogue-aware ducking، loudness/true peak، de-esser/noise reduction optional.
- OCIO/ACES profiles، shot matching، scopes and visual quality.
- Multiformat output: 16:9 و9:16 و1:1 و4:5 مع adaptive reframing.

## مرحلة 4 - Search & Learning Loop

- Scheduled repository/model/patent watch with change detection and license diffs.
- Asset semantic search with provenance and duplicate detection.
- Evaluation set: human-rated edit samples, shot selection labels, motion quality and audio quality.
- Preference memory per brand/project (only user-approved reusable rules).
- A/B render variants and measurable iteration, no silent overwrite.

## مرحلة 5 - Smart Render الحقيقي

- Frame-accurate dependency graph.
- Time-range invalidation per compositor node.
- Keyframe-safe segment rendering and muxing without audio drift.
- Cache verification by artifact hash and frame checksums.
- Benchmarks prove only affected layers/segments were recomputed.

## Anti-patterns

- لا تضف particles أو lens flares أو glitch أو speed ramps لمجرد أنها تبدو مثيرة.
- لا تجعل كل cut على beat؛ الكلام والحركة أهم من شبكة الإيقاع.
- لا تكرر نفس transition طوال الفيديو.
- لا تنشئ شخصيات أو أشخاصًا أو ماسكوت إذا لم يطلب brief ذلك.
- لا تستخدم أصولًا مجهولة الترخيص ولا تشغل مستودعات عشوائية.
- لا تسلّم master قبل فحص الصورة والصوت والتوقيت والتراخيص.
