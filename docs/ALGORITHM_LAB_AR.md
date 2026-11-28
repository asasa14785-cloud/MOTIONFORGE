# مختبر الخوارزميات - ما يجعل MOTIONFORGE مختلفًا

هذه تصميمات خوارزمية أولية قابلة للاختبار، وليست ادعاءات أنها حلول علمية مثبتة أو خالية من براءات الغير. يتم قياس كل واحدة على فيديوهات مرجعية متنوعة، ثم تعديلها.

## A. MULTI-SIGNAL SHOT INTELLIGENCE

### المشكلة

Scene detection يعطي حدودًا بصرية مرشحة، لكنه لا يعرف إن كانت اللقطة مفيدة أو جميلة أو تقطع فعلًا مكتملًا. والنص المفرغ لا يعرف قيمة الحركة. والموسيقى لا تعرف المعنى.

### التصميم

كوّن متجهًا لكل Shot:

```json
{
  "shot_id": "S004",
  "start": 12.4,
  "end": 16.8,
  "signals": {
    "scene_change_confidence": 0.83,
    "visual_quality": 0.78,
    "motion_energy": 0.61,
    "semantic_relevance": 0.94,
    "novelty": 0.72,
    "speech_completeness": 0.91,
    "music_alignment": 0.67,
    "negative_space": 0.88
  }
}
```

### Scoring

لا نستخدم أوزانًا ثابتة لكل فيديو. نعتمد Profile حسب الغرض:

- Ad: Hook/brand/product visibility.
- Tutorial: Clarity/continuity/legibility.
- Music promo: Rhythm/motion peak/visual variation.
- Portfolio: Distinctiveness/finish/control.

`Shot Utility = weighted(features) - redundancy - technical_penalties`.

بعد ذلك نستخدم Diversity Penalty حتى لا يختار المحرك خمس لقطات متشابهة متتالية. كل درجة تُرجع سببًا ومصادرها، ولا تعتمد على أرقام VLM غير موثقة وحدها.

## B. MOTION EVENT COUPLER

### المبدأ

اربط الحدث الحركي برد فعل بصري/صوتي فقط عندما توجد علاقة دلالية.

1. استخراج Object/Point trajectories أو Optical Flow.
2. تقدير السرعة والتسارع والاتجاه والتوقف.
3. تقسيم الحركة إلى أحداث: impact، rebound، acceleration، oscillation، rotation، drift، reveal، stop.
4. قياس Confidence وOcclusion.
5. اقتراح `motion_module_id` و`audio_event_id` من مكتبة مرخصة.
6. اختبار التوقيت على Preview.

مثال: اصطدام منتج على طاولة قد يبرر Contact Ring أو Low Thump. كلمة متحركة داخل تصميم editorial لا تستلزم إضافة صوت اصطدام. لا نفعّل المؤثر افتراضيًا عند كل Motion.

## C. RHYTHM + ACTION ALIGNMENT

نحسب شبكة إيقاع متعددة المستويات:

- Bar / Downbeat / Beat / Sub-beat.
- Speech pause / syllabic stress / phrase boundary.
- Visual motion onset / peak / settle.

ثم نصنف نقاط القطع المرشحة:

`candidate = f(audio_grid, speech_boundary, visual_peak, shot_role, continuity)`

وتكون النتيجة مجموعة خيارات مع تفسيرها، لا Cut واحد حتمي. نمنع القطع أثناء كلمة أو حركة منتج محورية إلا إذا كان ذلك مقصودًا إبداعيًا.

## D. DELTA RENDER CACHE

### الهدف

إذا تغير نص في طبقة، لا نعيد رندر طبقة 3D أو الصوت إذا لم تعتمد عليه.

كل Node يسجل:

- `node_id`, `node_type`, `input_hashes`, `parameter_hash`, `version`, `time_ranges`, `asset_hashes`, `output_artifact`.
- `depends_on[]`.

عند تعديل أي Input:

1. احسب Fingerprint جديدًا.
2. حدد العقدة التي تغيرت.
3. مرّر invalidation إلى جميع العقد التابعة لها فقط.
4. طبّق نطاقًا زمنيًا إن كان التغيير محصورًا بفترة من المقطع.
5. أعد استخدام المخرجات الصالحة.

في النسخة الحالية يوجد Prototype لـDependency Graph وتغيير العقد؛ أما Cache على مستوى كل Frame/interval داخل كل Compositor فيحتاج Adapter تنفيذي خاص بالمحرك.

## E. ASSET PROVENANCE GRAPH

كل أصل يسجل:

`asset_id -> source_url -> author -> license_id -> license_version -> permissions -> attribution -> checksum -> downloaded_at -> project_usage[]`.

لا يكفي أن تقول صفحة بحث «Free». الأصل لا يُستخدم قبل التأكد من صفحة المصدر وشروط الاستخدام والحق في التعديل والتوزيع والاستخدام التجاري.

## F. CREATIVE DIRECTION SEARCH

بدل سؤال النموذج «اعمل موشن احترافي»:

1. وصف المحتوى والغرض والجمهور.
2. استخراج Style DNA من المراجع: كثافة النص، المساحة الفارغة، زوايا الحركة، وزن الخط، القص، الإيقاع، الانتقالات، عمق الطبقات.
3. تقييم 3 اتجاهات مغايرة في الحركة/المادة/التكوين، لا تغيير الألوان فقط.
4. بناء Mini-storyboard للاتجاهات.
5. اختيار الفكرة ذات تميز واضح، مع إبقاء المنتج/المعنى مقروءًا.

## G. QUALITY CRITIC LOOP

يعمل بعد كل Preview:

1. يلتقط بداية/ذروة/نهاية كل Motion Beat.
2. يقيس النص الآمن والتباين والقص.
3. يراجع المزامنة مع الكلام والـBeat.
4. يتحقق من Mask/Tracking drift.
5. يقارن الناتج بالموجز والمراجع.
6. يصنف العيوب: Blocker / High / Medium / Polish.
7. يصلح العيوب ذات الأثر الكبير ويعيد Preview، لا يعيد بناء الكل.

## H. THREE-HYPOTHESIS EDITORIAL SEARCH

على كل مشروع مهم، يبني الوكيل ثلاث نسخ Plan قبل الرندر النهائي:

- A: Narrative - وضوح القصة والسبب والنتيجة.
- B: Rhythm - إيقاع أسرع وربط أقوى بالصوت.
- C: Premium - حركة أقل، تفاصيل أدق، Hold أطول وجودة عرض المنتج.

يقيّم كل واحدة في: Story clarity، Hook strength، Pace، Distinctiveness، Brand fit، Audio fit، Motion necessity، Production cost. يعرض سبب الاختيار، ويمكن إخراج Preview منخفض الجودة لكل نسخة.

## I. IMPLEMENTED: PROFILE-AWARE SHOT UTILITY SCORING

الوحدة `core/scoring.py` تنفذ أول نسخة فعلية من Scoring متعدد الإشارات. المدخلات تأتي من محلل الصورة/الوكيل وتُحوّل إلى درجات normalized من 0 إلى 1. Profiles مختلفة للإعلان والتعليم والموسيقى والـPortfolio. هناك خصومات مستقلة للعيوب التقنية والتكرار والضبابية ومشكلات الاستمرارية. يمكن بعد ذلك عمل shortlist متنوع باستخدام `cluster_id` لتقليل اختيار لقطات متشابهة.

```bash
motionforge score-shots examples/shot_signals.json --profile ad --select 8 --out projects/job/analysis/shot_rank.json
```

هذه الوحدة لا تستخرج الدرجات بصريًا من الفيديو وحدها؛ يجب أن يوفرها محلل رؤية أو الوكيل مع Evidence. ولا تعد درجة عالية قرارًا تحريريًا نهائيًا.

## J. IMPLEMENTED: MULTI-SIGNAL RHYTHM CANDIDATE RANKING

`core/rhythm.py` يرتب نقاط القطع المرشحة من حيث قربها إلى Beat، وحدود الجمل، والقمم البصرية، والقيمة الدلالية، مع عقوبة واضحة للقطع داخل الكلام ومخاطر الاستمرارية.

```bash
motionforge rhythm-map examples/rhythm_candidates.json --radius 0.35 --out projects/job/analysis/rhythm_candidates_ranked.json
```

الترتيب توصية فقط. لا يضمن أن أي نقطة مناسبة قبل فحص الكلام والفعل والصوت كاملًا.
