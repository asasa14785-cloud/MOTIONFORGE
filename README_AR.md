# MOTIONFORGE
## منظومة الوكيل المستقل للمونتاج والموشن جرافيك وما بعد الإنتاج

**الإصدار الأولي:** 0.1.0  
**تاريخ البحث والتجميع:** 28 نوفمبر 2026  
**الحالة:** MVP هندسي قابل للتثبيت + أدوات تحليل/بحث/تخطيط/تركيب أولية. ليس محررًا احترافيًا مكتملًا ولا يضمن أن كل الفيديوهات ستُحرر تلقائيًا دون مراجعة.

---

## الفكرة

أعطِ الوكيل فيديو خامًا وموجزًا قصيرًا عن الهدف. MOTIONFORGE يجهّز له بيئة إنتاج منظمة، ويعطيه واجهات واضحة كي:

1. يفحص الملف الأصلي دون تغييره.
2. ينشئ خريطة مشاهد وصور معاينة وبيانات صوتية.
3. يقرأ المحتوى المنطوق والتكوين البصري ويصوغ أكثر من اتجاه إخراجي.
4. يختار خطة مونتاج قابلة لإعادة التشغيل بدل أوامر متفرقة غير قابلة للتتبع.
5. يبحث عن محركات وأصول ونماذج مناسبة مع مراجعة التراخيص.
6. يبني جرافيكًا منفصلًا فوق الفيديو، ويرندر طبقات الإضافة فقط.
7. يركّب النتيجة، ثم يشغّل بوابات الجودة قبل التسليم.

**لا يوجد ادعاء أن النظام الأول أو الوحيد في السوق.** توجد أدوات Agentic تحرير ورندر قوية بالفعل. ما نبنيه هو طبقة تنسيق تربط الاستخبارات التحريرية والبحث والأصول والتراخيص والتخطيط والرندر المرحلي في مسار واحد.

## ما الذي تم بناؤه في هذه الحزمة؟

- CLI بلغة Python: تحليل فيديو، كشف تغيرات مرشحة، Contact Sheet، تحليل صمت/مستوى الصوت، إنشاء مشروع، مسودة EDL، التحقق من الخطة، توليد مشروع HyperFrames للـOverlay، التركيب، وفحص ميتاداتا الناتج.
- MCP Server اختياري يتيح للوكيل تشغيل الوظائف نفسها كأدوات.
- Research Adapters حقيقية لـGitHub وHugging Face وOpenverse وPoly Haven، ومولد استعلامات Google Patents.
- سجلات مصادر الأدوات والأصول وبراءات الاختراع، وسياسة تراخيص، وكتالوج 36 وحدة Motion بعقود مدخلات/حركة/تتبع/Alpha/Fallback.
- Master Agent Prompt وAGENTS.md ومهارات متخصصة.
- نظام Cache أولي قائم على بصمة الاعتماديات وإبطال الوحدات المتأثرة فقط.
- حزمة المرجع السابق كاملة داخل `reference/previous-motion-reference-kit/`، مع كتالوج الـ36 وحدة و48 لوحة Storyboarder.

## فحص ما قبل النشر

```bash
scripts/validate-release.sh
scripts/research-watch.sh "video editing motion graphics agent"
```

يشغّل Compile وPytest ويفحص سلامة ملفات JSON/YAML في الحزمة.

## متطلبات التشغيل

- Python 3.11 أو أحدث.
- FFmpeg وFFprobe.
- Git.
- Node.js 22+ وnpm/npx إذا أردت تشغيل HyperFrames.
- GPU اختياري؛ مراحل الفحص الأساسية تعمل دون GPU.

## تثبيت سريع - Linux/macOS

```bash
git clone <YOUR_MOTIONFORGE_REPOSITORY_URL>
cd MOTIONFORGE
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[mcp,scene,otio,vision,audio,research,quality]"
python -m motionforge.cli doctor
```

أو استخدم `scripts/install-linux.sh` بعد تعديل إعداداته إن لزم.

## تثبيت سريع - Windows PowerShell

```powershell
git clone <YOUR_MOTIONFORGE_REPOSITORY_URL>
cd MOTIONFORGE
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[mcp,scene,otio,vision,audio,research,quality]"
python -m motionforge.cli doctor
```

## أول تجربة بفيديو خام

```bash
motionforge analyze "path/to/raw_video.mp4" --out "projects/client_job_001"
motionforge plan "projects/client_job_001" --style "editorial-premium"
motionforge validate "projects/client_job_001/plans/edit_plan.json"
```

يفتح الوكيل `analysis/contact_sheet.jpg` و`scene_candidates.json` و`audio_report.json`، ثم يكمل الخطة داخل `plans/edit_plan.json`. العلامات المكتشفة آليًا **مرشحة وليست قرارات مونتاج مؤكدة**.

بعد أن يملأ الوكيل مقاطع الجرافيك في الخطة:

```bash
motionforge build-overlay "projects/client_job_001/plans/edit_plan.json" --out "projects/client_job_001/motion_overlay"
cd "projects/client_job_001/motion_overlay"
npm install
npm exec -- hyperframes lint
npm exec -- hyperframes inspect --json
npm exec -- hyperframes render --format webm --fps 24 --output overlay.webm
cd ../../..
motionforge composite "path/to/raw_video.mp4" "projects/client_job_001/motion_overlay/overlay.webm" --out "projects/client_job_001/renders/final/master.mp4"
motionforge qc "projects/client_job_001/renders/final/master.mp4" --expected "projects/client_job_001/project.json" --out "projects/client_job_001/renders/final/qc.json"
```

ملاحظة: قد تحتاج تمرير ملف Expected Profile يدويًا من حقول `media` في `project.json` في بعض مسارات QC؛ راجع `docs/PIPELINE_AR.md`.

## أدوات البحث الحي

```bash
motionforge inspect-github "owner/repository" --out research/repository_review.json
motionforge research github "video editing agent ffmpeg MCP" --limit 15 --out research/github.json
motionforge research huggingface "video understanding" --kind models --limit 15
motionforge research openverse "industrial machine sound" --kind audio --limit 10
motionforge research polyhaven "brushed metal concrete studio" --limit 10
motionforge research pexels "industrial machine" --kind videos --limit 10
motionforge research pixabay "industrial machine" --kind videos --limit 10
motionforge research patents "motion-aware video overlays" --topic motion_event_effects
motionforge research all "video motion tracking typography agentic editing" --limit 8 --out research/snapshot.json
```

يمكن وضع `GITHUB_TOKEN` و`GITLAB_TOKEN` و`HF_TOKEN` و`PEXELS_API_KEY` و`PIXABAY_API_KEY` في متغيرات البيئة لرفع حدود الوصول أو الوصول إلى موارد خاصة/مقيدة. لا تضع المفاتيح في المستودع. ملاحظة: Pexels أعلن توقف إصدار مفاتيح API جديدة بتاريخ 28 نوفمبر 2026؛ يظل المحول مفيدًا لمن لديه مفتاح سابق. ويُخزّن رد Pixabay 24 ساعة وفق شروط API.

## متابعة حالة المشروع وحقوق الأصول

```bash
motionforge state-show projects/job-001
motionforge rights-check projects/job-001/rights_ledger.json --out projects/job-001/analysis/rights_report.json
motionforge state-transition projects/job-001 ASSETS_READY --rights-commercial-ready --note "Rights check passed"
```

لا يمكن اعتماد المشروع دون `qc_critical_count=0` في انتقال APPROVED. راجع `docs/STATE_GRAPH_AR.md`.

## MCP للوكيل

ثبّت الإضافة الاختيارية:

```bash
pip install -e ".[mcp]"
python -m motionforge.mcp_server
```

أضف MCP server إلى إعدادات بيئة الوكيل حسب تنسيق العميل. مثال عام:

```json
{
  "mcpServers": {
    "motionforge": {
      "command": "/ABSOLUTE/PATH/TO/MOTIONFORGE/.venv/bin/python",
      "args": ["-m", "motionforge.mcp_server"],
      "env": {"PYTHONPATH": "/ABSOLUTE/PATH/TO/MOTIONFORGE/src"}
    }
  }
}
```

على Windows استخدم المسار المطلق إلى `.venv\\Scripts\\python.exe`.

## مبادئ لا تتغير

- الملف الخام Read-only؛ لا تكتب فوقه مطلقًا.
- كل قرار تحرير يتسجل في JSON/OTIO، ويمكن إعادة تشغيله.
- طبقات الموشن مستقلة وشفافة؛ لا تدخل الخلفية في رندر الجرافيك.
- لا يتم تنزيل أو تشغيل مستودع عشوائي تلقائيًا.
- لا يستخدم أي أصل تجاري قبل تسجيل الرابط والترخيص والنسخة والإسناد المطلوب.
- لا يُسمح بأن تتغلب المؤثرات على الفكرة أو وضوح المنتج/الرسالة.
- يجب مقارنة 3 اتجاهات إخراجية على الأقل قبل اختيار النسخة الرئيسية في الحملات المهمة.
- لا يعتمد قرار القص النهائي على مشهد آلي أو Transcript وحده.

## حدود النسخة 0.1

هذه نسخة أساس قابلة للاختبار والتوسيع. كشف المشاهد، Contact Sheet، التحليل الصوتي البدائي، خطة JSON، البحث عن المصادر، تركيب Overlay، ومخطط Cache لها تنفيذ أولي. أما فهم الصورة دلاليًا، التفريغ المتقدم، كشف الأشخاص/الأشياء، التتبع وRoto، اختيار الموسيقى، توليد تصميمات Motion متكاملة، والمراجعة البصرية بالـVLM فتُوصل كمحركات اختيارية منفصلة حسب البيئة والنماذج والتراخيص. لا تدّعِ أن هذه المكونات نُفذت لمجرد وجودها في خريطة الطريق.

## نقاط الدخول

- `SYSTEM_PROMPT_AR.md` - البرومبت الرئيسي للوكيل.
- `AGENTS.md` - قواعد تشغيل أي Coding Agent داخل المستودع.
- `docs/ARCHITECTURE_AR.md` - المعمارية.
- `docs/RESEARCH_REPORT_AR.md` - المستودعات والمصادر التي تمت مراجعتها.
- `docs/PATENT_INSIGHTS_AR.md` - الأفكار المستخلصة من براءات الاختراع وحدود استخدامها.
- `docs/ALGORITHM_LAB_AR.md` - الخوارزميات التي تميز المنظومة.
- `docs/LICENSE_POLICY_AR.md` - سياسة التراخيص وسلامة التنزيل.
- `docs/PIPELINE_AR.md` - مسار العمل التشغيلي.
- `docs/STATE_GRAPH_AR.md` - State Graph وبوابات الحقوق وQC.
- `docs/PATENT_SEARCH_PLAYBOOK_AR.md` - بروتوكول البحث في البراءات وتحويلها إلى مبادئ هندسية.
- `registry/` - السجلات الحية القابلة للتحديث، بما فيها مصادر الأدوات والأصول والبراءات و36 وحدة حركة.
- `docs/REGISTRY_GUIDE_AR.md` - تفسير السجلات وما إذا كانت تعريفات أو تنفيذات فعلية.
- `docs/VALIDATION_AR.md` - سجل الاختبارات والقيود التي لم تُختبر بعد.

### البحث المتوازي في عدة فهارس

```bash
motionforge research all "video motion tracking typography agentic editing" --limit 8 --out research/snapshot.json
```

يبحث هذا الأمر بالتوازي في GitHub وGitLab وCodeberg وHugging Face Models وarXiv وOpenverse Images وPoly Haven وPexels وPixabay (إن توفرت مفاتيح API)، ويبني روابط اكتشاف براءات مرتبطة بالموضوع. يوجد أيضًا `scripts/research-watch.sh` وGitHub Actions أسبوعي لإنتاج Snapshot بحثي كـArtifact؛ لا يقوم الـworkflow بتنزيل أو تثبيت أي نتيجة. كل مزود يفشل بصورة مستقلة، ولا يتم Clone أو Download أو Execute لأي نتيجة تلقائيًا. استعلام البراءة يخرج روابط اكتشاف؛ القراءة القانونية والتحقق من المطالبات والعائلة والأحداث القانونية يتم عبر مكاتب البراءات الرسمية.

### ترتيب اللقطات ومحاذاة القطع

```bash
motionforge score-shots examples/shot_signals.json --profile ad --select 8
motionforge rhythm-map examples/rhythm_candidates.json --radius 0.35
```

هذه الخوارزميات تستهلك إشارات مطبّعة يقدمها محلل الرؤية/الوكيل؛ لا تدّعي أنها تستخرج المعنى أو الكلام بنفسها. كل المخرجات تظل مرشحات للمراجعة.

### سجل الحقوق

استخدم `schemas/rights_ledger.schema.json` لإنشاء `rights_ledger.json` لكل مشروع. افصل ترخيص الكود عن الأوزان والـdatasets والأصول، وسجل إثبات المصدر والنسخة وSHA-256 والإسناد. لا تعتمد على وسم License tag وحده.


## الرفع إلى GitHub

1. أنشئ مستودعًا فارغًا باسم `MOTIONFORGE` في حسابك، ولا تضف README أو License من الموقع.
2. من مجلد المشروع بعد فك الضغط نفّذ:

```bash
./scripts/push-to-github.sh https://github.com/USERNAME/MOTIONFORGE.git
```

على Windows استخدم Git Bash لهذا السكربت، أو نفّذ أوامر Git اليدوية. بعد الرفع يقدر الوكيل ينزل المستودع ويقرأ `examples/AGENT_INSTALL_PROMPT.txt` لتثبيته. لم يتم رفع المشروع نيابة عنك إلى GitHub من بيئة هذه المحادثة.
