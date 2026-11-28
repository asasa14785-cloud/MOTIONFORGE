# استراتيجية البحث المستمر - Repository / Model / Asset / Patent Intelligence

## لماذا ليست قائمة مفضلة ثابتة؟

المستودع الجيد اليوم قد يتوقف أو تتغير رخصته أو تصبح تبعياته غير قابلة للبناء. لذلك يبحث MOTIONFORGE عند كل مشروع أو تحديث دوري، ويحتفظ بنسخ نتائج (snapshots) للإصدار والرخصة والـcommit والتبعيات.

## تقييم المستودع

Research Fit Score من 100، ليس قرارًا آليًا نهائيًا:

- 20: قدرة مطلوبة بوضوح في خط الإنتاج.
- 15: آخر تحديث/إصدار معقول والاستجابة للمشكلات.
- 15: بناء واختبارات CI قابلة لإعادة الإنتاج.
- 15: رخصة واضحة وملائمة للاستخدام.
- 10: وثائق وأمثلة وواجهات API.
- 10: كلفة التشغيل وGPU/VRAM والوقت.
- 10: أمان التبعيات وإمكانية العزل.
- 5: تصدير ملفات قابلة للتحرير أو تكامل مع Timeline.

**Hard stops:** archived، license missing/unknown، تحذير أمني غير محلول، weights لا تسمح بالاستخدام المقصود، أو شروط API غير مناسبة.

## مجالات البحث

1. Video intelligence: scene boundaries، temporal localization، highlight scoring، OCR، image quality، action phases، object/planar tracking، depth، segmentation.
2. Editorial: transcript timeline، speech-aware cuts، duplicate detection، narrative sequencing، reframing.
3. Motion: typography systems، procedural animation، 2D/3D graphics، transitions، UI motion، vector animation، reactive graphics.
4. VFX: optical flow، camera tracking، masks، rotoscoping، matting، stabilization، motion blur.
5. Audio: ASR، forced alignment، diarization، VAD، music/speech separation، beat/onset، denoise، loudness، room tone، SFX retrieval.
6. Color: ACES/OCIO، shot matching، HDR/SDR transforms، gamut mapping، denoise/sharpen.
7. Rendering: deterministic timeline renderer، alpha output، GPU acceleration، distributed render، dependency cache، partial invalidation.
8. Assets: textures، HDRI، fonts، icons، SFX، ambience، transitions/templates، LUTs، motion presets، 3D assets.

## بحث البراءات

ابدأ باستعلامات مشكلة/حل لا أسماء منتجات فقط. استخدم عبارات ومرادفات متعددة، وجرّب CPC/IPC عند معرفة التصنيف. سجّل publication number وpriority/filing/grant dates وassignees/inventors وfamily وcitations وclaims المستقلة والتابعة وjurisdictions وlegal events وexpiry/maintenance وprior art ومبدأ التصميم المستخلص.

مصادر البحث الموصى بها: Google Patents للاستكشاف، USPTO Patent Public Search وPatent Center للولايات المتحدة، WIPO PATENTSCOPE للطلبات الدولية، وEPO Espacenet/OPS للوثائق والعائلات. لا يوجد مصدر واحد يغطي كل مستند منشور أو كل وضع قانوني؛ تعدد المصادر ضروري. انظر الروابط الرسمية في `registry/research_sources.yaml`.

بحسب EPO، Espacenet متجدد يوميًا ويتيح معلومات عن أكثر من 150 مليون وثيقة، لكنه لا يسمح بالاستخراج الآلي الكثيف من واجهته. استخدم خدمات EPO OPS وفق شروط مزود الخدمة عند بناء تكامل برمجي. <https://www.epo.org/en/searching-for-patents/technical/espacenet>

## دورة اعتماد نتيجة بحث

`candidate → inspect source → read license → install isolated → smoke test → benchmark → register adapter → approve for production`

احفظ snapshots في `research/snapshots/YYYY-MM-DD/`، ولا تعدّل سجل الإنتاج دون diff ومراجعة.
