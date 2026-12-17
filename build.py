#!/usr/bin/env python3
"""Static site generator for jeddahmzlat.com (10 Arabic pages).

Run:  python3 build.py
Output: one folder per page (e.g. car-shades/index.html), plus sitemap.xml and robots.txt.
No packages needed. Edit the DATA section below to change text, phone, services.
"""
import json
import os
from urllib.parse import quote

# ------------------------------------------------------------------ settings
DOMAIN = "https://jeddahmzlat.com"
BRAND = "مؤسسة جدة للمظلات والسواتر"
PHONE_DISPLAY = "0508212426"
PHONE_TEL = "+966508212426"
WA = "966508212426"
EMAIL = "info@jeddahmzlat.com"
INSTAGRAM = "https://www.instagram.com/madlat_jeddah"
# While True: every page gets noindex and robots.txt blocks crawlers (demo / staging).
# Set to False on launch day, then run build.py again.
NOINDEX = True
# While True: a small "preview" banner is shown on top of every page.
PREVIEW_BANNER = True
YEAR = 2026

DISTRICTS = ["الصفا", "الروضة", "النزهة", "الشاطئ", "الحمراء", "أبحر الشمالية", "السلامة",
             "البوادي", "الرحاب", "المرجان", "الزهراء", "الفيحاء"]

# ------------------------------------------------------------------ illustrations
def scene(kind):
    """Original SVG illustrations (480x300) used as temporary images."""
    base = ('<svg viewBox="0 0 480 300" role="img" aria-label="{label}" xmlns="http://www.w3.org/2000/svg">'
            '<rect width="480" height="300" fill="url(#g-sky)" rx="12"/>{body}</svg>')
    ground = '<rect y="236" width="480" height="64" fill="{c}"/>'
    if kind == "car":
        label = "رسم توضيحي لمظلة سيارات"
        body = (ground.format(c="#9aa2a8") +
                '<circle cx="400" cy="60" r="28" fill="#f7c948"/>'
                '<g fill="#2b3a47"><rect x="58" y="100" width="8" height="138"/><rect x="236" y="100" width="8" height="138"/><rect x="414" y="100" width="8" height="138"/></g>'
                '<path d="M30 100 L240 60 L450 100 L450 114 L30 114Z" fill="#0e7ea6"/>'
                '<path d="M30 100 L240 60 L450 100" fill="none" stroke="#f2a31b" stroke-width="5" stroke-linejoin="round"/>'
                '<rect x="92" y="188" width="124" height="38" rx="14" fill="#c8362d"/><rect x="118" y="166" width="74" height="30" rx="12" fill="#a82a23"/><circle cx="120" cy="228" r="14" fill="#1c2630"/><circle cx="190" cy="228" r="14" fill="#1c2630"/>'
                '<rect x="268" y="188" width="124" height="38" rx="14" fill="#e8e8e8"/><rect x="294" y="166" width="74" height="30" rx="12" fill="#cfcfcf"/><circle cx="296" cy="228" r="14" fill="#1c2630"/><circle cx="366" cy="228" r="14" fill="#1c2630"/>')
    elif kind == "screen":
        label = "رسم توضيحي لسواتر منزلية"
        body = (ground.format(c="#b9b19e") +
                '<g fill="#2b3a47">' + "".join(f'<rect x="{x}" y="70" width="9" height="168"/>' for x in (40, 150, 260, 370)) + '</g>'
                '<g stroke="#0e7ea6" stroke-width="7">' + "".join(f'<line x1="{x}" y1="{y}" x2="{x+110}" y2="{y}"/>' for x in (49, 159, 269) for y in (92, 122, 152, 182, 212)) + '</g>')
    elif kind == "hangar":
        label = "رسم توضيحي لهنجر ومستودع"
        body = (ground.format(c="#a7a08c") +
                '<path d="M40 238 L40 130 Q240 20 440 130 L440 238Z" fill="#c9d1d7" stroke="#2b3a47" stroke-width="6"/>'
                '<g stroke="#8e9aa3" stroke-width="4"><line x1="110" y1="88" x2="110" y2="238"/><line x1="175" y1="60" x2="175" y2="238"/><line x1="240" y1="52" x2="240" y2="238"/><line x1="305" y1="60" x2="305" y2="238"/><line x1="370" y1="88" x2="370" y2="238"/></g>'
                '<rect x="200" y="160" width="80" height="78" fill="#2b3a47"/>')
    elif kind == "pergola":
        label = "رسم توضيحي لبرجولة"
        body = (ground.format(c="#9db08a") +
                '<g fill="#2b3a47"><rect x="70" y="90" width="10" height="148"/><rect x="400" y="90" width="10" height="148"/></g>'
                '<rect x="48" y="80" width="384" height="12" fill="#2b3a47"/>'
                '<g fill="#2b3a47">' + "".join(f'<rect x="{x}" y="64" width="8" height="18"/>' for x in range(78, 420, 46)) + '</g>'
                '<rect x="150" y="196" width="180" height="14" rx="4" fill="#f2a31b"/><rect x="170" y="210" width="8" height="28" fill="#2b3a47"/><rect x="302" y="210" width="8" height="28" fill="#2b3a47"/>')
    elif kind == "fence":
        label = "رسم توضيحي لشبوك وأسوار"
        body = (ground.format(c="#b9b19e") +
                '<g stroke="#2b3a47" stroke-width="4" fill="none"><path d="M20 120 H460 M20 160 H460 M20 200 H460"/>' +
                "".join(f'<path d="M{x} 110 V238"/>' for x in range(20, 470, 44)) + '</g>')
    elif kind == "annex":
        label = "رسم توضيحي لملحق خارجي"
        body = (ground.format(c="#a7a08c") +
                '<rect x="50" y="100" width="380" height="138" fill="#f1e9d7" stroke="#2b3a47" stroke-width="5"/>'
                '<path d="M40 100 L240 60 L440 100Z" fill="#2b3a47"/>'
                '<g fill="#bfe3f2" stroke="#2b3a47" stroke-width="4"><rect x="74" y="124" width="90" height="94"/><rect x="195" y="124" width="90" height="94"/><rect x="316" y="124" width="90" height="94"/></g>')
    elif kind == "panel":
        label = "رسم توضيحي لألواح ساندوتش بانل وكلادينج"
        body = ('<rect x="40" y="50" width="400" height="190" fill="#cfd6db" stroke="#2b3a47" stroke-width="5"/>'
                '<g stroke="#8e9aa3" stroke-width="4">' + "".join(f'<line x1="{x}" y1="50" x2="{x}" y2="240"/>' for x in range(100, 440, 60)) + '</g>'
                '<rect x="40" y="236" width="400" height="8" fill="#2b3a47"/>' + ground.format(c="#a7a08c").replace('y="236"', 'y="244"').replace('height="64"', 'height="56"'))
    elif kind == "build":
        label = "رسم توضيحي لأعمال مقاولات وبناء"
        body = (ground.format(c="#a7a08c") +
                '<rect x="90" y="110" width="220" height="128" fill="#e9dfc9" stroke="#2b3a47" stroke-width="5"/>'
                '<path d="M80 110 L200 60 L320 110Z" fill="#c8362d"/>'
                '<rect x="180" y="160" width="40" height="78" fill="#2b3a47"/>'
                '<g stroke="#f2a31b" stroke-width="5"><line x1="340" y1="238" x2="340" y2="90"/><line x1="400" y1="238" x2="400" y2="90"/><line x1="340" y1="130" x2="400" y2="130"/><line x1="340" y1="180" x2="400" y2="180"/><line x1="340" y1="90" x2="400" y2="90"/></g>')
    else:
        label = "رسم توضيحي"
        body = ground.format(c="#9aa2a8")
    return base.format(label=label, body=body)


# ------------------------------------------------------------------ DATA: service pages
SERVICES = [
    dict(slug="car-shades", art="car", name="مظلات سيارات",
         title="تركيب مظلات سيارات في جدة | " + BRAND,
         desc="تركيب مظلات سيارات في جدة: مظلات PVC بالشد وكابولي وهرمية للمنازل والمجمعات. معاينة مجانية وعرض سعر مكتوب.",
         h1="تركيب مظلات سيارات في جدة",
         lead="احمِ سيارتك من الشمس والحرارة بمظلة مصممة حسب مساحة منزلك. نصمم ونركّب مظلات PVC وشد إنشائي وكابولي في جميع أحياء جدة.",
         short="مظلات PVC وشد إنشائي وكابولي للمنازل والمجمعات.",
         intro=["مظلة السيارات هي أبسط طريقة لتخفيف حرارة السيارة في صيف جدة وحمايتها من الغبار وأشعة الشمس. نختار معك الشكل المناسب لمدخلك وعدد سياراتك، ثم نقيس ونركّب.",
                "نبدأ بمعاينة مجانية في موقعك، ثم نعطيك عرض سعر مكتوب يوضح المقاس والخامة والضمان قبل أي تنفيذ."],
         table=("النوع", "مناسب لـ", "ميزته", [
             ("مظلة PVC بالشد", "سيارة أو سيارتين", "شكل عصري وتركيب سريع"),
             ("مظلة كابولي", "مداخل ضيقة", "عمود واحد ومساحة أوسع للحركة"),
             ("مظلة هرمية أو مدرجة", "٣ سيارات أو أكثر", "تغطية كبيرة وشكل متناسق للمجمعات")]),
         why=[("معاينة وقياس في موقعك", "نقيس ونقترح التصميم الأنسب لمساحتك."),
              ("خامات تتحمل حرارة جدة", "هيكل حديد مدهون وقماش مقاوم للأشعة."),
              ("سعر مكتوب قبل التنفيذ", "لا مفاجآت في التكلفة."),
              ("ضمان وتسليم في الموعد", "مدة الضمان تُكتب في عرض السعر.")],
         faq=[("ما الفرق بين مظلة PVC والكابولي؟", "مظلة PVC بالشد قماشية وخفيفة، والكابولي بعمود واحد يوفر مساحة حركة أكبر عند المدخل."),
              ("كم تستغرق مدة التركيب؟", "غالباً بضعة أيام حسب الحجم، ونحدد الموعد في عرض السعر."),
              ("هل تعاينون في كل أحياء جدة؟", "نعم، نخدم جميع الأحياء.")],
         related=["screens", "pergolas", "hangars"]),
    dict(slug="screens", art="screen", name="سواتر منزلية",
         title="سواتر منزلية في جدة | تركيب سواتر وخصوصية | " + BRAND,
         desc="تركيب سواتر منزلية في جدة للأسوار والحدائق والأسطح: خصوصية وشكل مرتب. معاينة مجانية وعرض سعر عبر واتساب.",
         h1="سواتر منزلية في جدة",
         lead="سواتر للخصوصية بأشكال وألوان متعددة للأسوار والحدائق والأسطح، تُركّب بشكل مرتب وبمقاسات دقيقة.",
         short="سواتر للخصوصية بأشكال وألوان متعددة للأسوار والحدائق.",
         intro=["السواتر تعطي بيتك خصوصية وتحجب الرؤية من الجيران والشارع، وتحسّن شكل السور والحديقة. نركّبها على الأسوار الحالية أو على هيكل جديد.",
                "أرسل لنا صورة المكان والطول التقريبي عبر واتساب، وتصلك فكرة أولية وسعر تقديري قبل المعاينة."],
         table=("النوع", "مناسب لـ", "ميزته", [
             ("سواتر WPC", "الأسوار والحدائق", "مظهر قريب من الخشب وتحمل جيد للرطوبة"),
             ("سواتر PVC", "الأسطح والأسوار", "خفيفة وسهلة التنظيف"),
             ("سواتر حديد وألواح", "الخصوصية العالية", "متانة وحجب كامل للرؤية")]),
         why=[("مقاسات حسب موقعك", "نقيس الطول والارتفاع ونصمم الساتر على المقاس."),
              ("ألوان وأشكال متنوعة", "تختار ما يناسب لون البيت والسور."),
              ("تركيب نظيف ومرتب", "نترك الموقع نظيفاً بعد التركيب."),
              ("سعر مكتوب قبل البدء", "تعرف التكلفة والمدة قبل التنفيذ.")],
         faq=[("هل أستطيع تركيب الساتر على سور موجود؟", "غالباً نعم، نعاين السور ونحدد طريقة التثبيت المناسبة."),
              ("هل الساتر يحجب الرؤية بالكامل؟", "يعتمد على النوع: بعض الأنواع تحجب بالكامل وبعضها يحجب جزئياً مع تهوية."),
              ("كيف أعرف السعر؟", "أرسل صورة المكان والطول التقريبي، ونرد عليك بتقدير مبدئي ثم نعاين ونثبّت السعر.")],
         related=["fences", "pergolas", "car-shades"]),
    dict(slug="hangars", art="hangar", name="هناجر ومستودعات",
         title="تركيب هناجر ومستودعات في جدة | " + BRAND,
         desc="تصميم وتركيب هناجر حديد ومستودعات وورش في جدة بمقاسات حسب الطلب. معاينة مجانية وعرض سعر مكتوب.",
         h1="تركيب هناجر ومستودعات في جدة",
         lead="هياكل حديد بمساحات كبيرة للمستودعات والورش والمصانع الصغيرة، بمقاسات حسب احتياجك.",
         short="هياكل حديد بمساحات كبيرة للمستودعات والورش.",
         intro=["الهنجر حل سريع واقتصادي لتوفير مساحة تخزين أو ورشة دون بناء خرساني طويل. نحدد المقاس والارتفاع والفتحات حسب نوع نشاطك.",
                "نبدأ بمعاينة الموقع وقياس الأرض، ثم نقدم عرضاً مكتوباً يوضح الهيكل والتغطية والمدة."],
         table=("النوع", "مناسب لـ", "ميزته", [
             ("هنجر حديد مفتوح", "الورش والتخزين الخارجي", "سريع التركيب وتهوية جيدة"),
             ("هنجر مغلق بألواح", "المستودعات", "حماية من الغبار والعوامل الجوية"),
             ("مظلات صناعية", "المصانع والمعدات", "تغطية كبيرة بتكلفة معقولة")]),
         why=[("مقاسات حسب الطلب", "نحدد الطول والعرض والارتفاع حسب نشاطك."),
              ("هيكل حديد مناسب للأحمال", "نختار الأعمدة والقطاعات حسب المساحة."),
              ("تنفيذ بسرعة", "نحدد جدولاً واضحاً للتركيب والتسليم."),
              ("ضمان حسب العمل", "مدة الضمان تُكتب في عرض السعر.")],
         faq=[("ما أقل مساحة تنفذونها؟", "ننفذ المساحات الصغيرة والكبيرة، أرسل لنا المقاس لنعطيك تقديراً."),
              ("هل تنفذون الهنجر المغلق بالساندوتش بانل؟", "نعم، ويمكن عزل الجدران والسقف حسب الحاجة."),
              ("كم تستغرق المدة؟", "تعتمد على المساحة، ونحددها في عرض السعر.")],
         related=["panels", "contracting", "fences"]),
    dict(slug="pergolas", art="pergola", name="برجولات",
         title="تركيب برجولات في جدة | برجولات حديد وخشب | " + BRAND,
         desc="تركيب برجولات حديد وخشب للحدائق والأسطح والجلسات الخارجية في جدة. معاينة مجانية وعرض سعر عبر واتساب.",
         h1="تركيب برجولات في جدة",
         lead="برجولات للحدائق والأسطح والجلسات الخارجية، تجمع بين الظل والشكل الجميل.",
         short="برجولات حديد وخشب للحدائق والأسطح والجلسات الخارجية.",
         intro=["البرجولة تحوّل زاوية الحديقة أو السطح إلى جلسة مظللة. نختار معك التصميم والخامة والتغطية (مفتوحة أو بسقف) بما يناسب استخدامك.",
                "نقيس المكان ونقترح التصميم، ثم نعطيك سعراً مكتوباً قبل التنفيذ."],
         table=("النوع", "مناسب لـ", "ميزته", [
             ("برجولة حديد", "الحدائق والأسطح", "متانة وصيانة قليلة"),
             ("برجولة خشب", "الجلسات الخارجية", "شكل دافئ وطبيعي"),
             ("برجولة بسقف", "الظل الكامل", "قماش أو ألواح حسب الحاجة")]),
         why=[("تصميم يناسب مكانك", "نقترح الشكل والمقاس حسب المساحة."),
              ("خامات تتحمل الجو", "دهان ومعالجة مناسبة للرطوبة والشمس."),
              ("تركيب مرتب", "تثبيت قوي وتشطيب نظيف."),
              ("سعر واضح", "مكتوب قبل البدء.")],
         faq=[("هل تناسب البرجولة الأسطح؟", "نعم، بعد معاينة السطح وتحديد طريقة التثبيت."),
              ("هل يمكن إضافة سقف؟", "نعم، قماش أو ألواح حسب رغبتك."),
              ("كم تكلفة البرجولة؟", "تعتمد على المساحة والخامة، أرسل الصورة والمقاس لنعطيك تقديراً.")],
         related=["car-shades", "fences", "screens"]),
    dict(slug="fences", art="fence", name="شبوك وأسوار",
         title="تركيب شبوك وأسوار في جدة | " + BRAND,
         desc="تركيب شبوك حديد وأسوار مجلفنة للمنازل والمزارع والمواقع في جدة. معاينة مجانية وعرض سعر مكتوب.",
         h1="تركيب شبوك وأسوار في جدة",
         lead="شبوك حديد وأسوار مجلفنة للمنازل والمزارع والمواقع والأراضي، بتركيب قوي وسعر واضح.",
         short="شبوك حديد وأسوار مجلفنة للمنازل والمزارع والمواقع.",
         intro=["السور أو الشبك يحمي أرضك وموقعك ويحدد حدودها. نركّب شبوكاً بأنواع وأطوال مختلفة حسب الغرض: منزل، مزرعة، موقع مشروع، أو أرض.",
                "أرسل لنا طول السور التقريبي وصورة الموقع، وتصلك فكرة أولية قبل المعاينة."],
         table=("النوع", "مناسب لـ", "ميزته", [
             ("شبك لحام حديد", "المواقع والأراضي", "قوة وتكلفة معقولة"),
             ("شبك مجلفن", "المزارع والأسوار الطويلة", "مقاوم للصدأ"),
             ("سور حديد مشغول", "واجهات المنازل", "شكل أنيق ومتانة")]),
         why=[("قياس الطول بدقة", "نحسب الأعمدة والكمية قبل التنفيذ."),
              ("تثبيت قوي", "أعمدة مثبتة بشكل متين."),
              ("خامات مناسبة للمناخ", "معالجة ضد الصدأ."),
              ("سعر مكتوب", "تعرف التكلفة قبل البدء.")],
         faq=[("هل تنفذون أسوار المزارع والأراضي؟", "نعم، داخل جدة وما حولها حسب الاتفاق."),
              ("هل الشبك يتأثر بالصدأ؟", "نستخدم معالجة أو تجليفاً حسب النوع لتقليل الصدأ."),
              ("كم المدة؟", "تعتمد على الطول، ونحددها في العرض.")],
         related=["screens", "hangars", "contracting"]),
    dict(slug="panels", art="panel", name="ساندوتش بانل وكلادينج",
         title="ساندوتش بانل وكلادينج ولكسان وشينكو في جدة | " + BRAND,
         desc="توريد وتركيب ساندوتش بانل وكلادينج ولكسان وشينكو في جدة للأسقف والجدران والواجهات. معاينة مجانية وعرض سعر.",
         h1="ساندوتش بانل وكلادينج في جدة",
         lead="توريد وتركيب ألواح الساندوتش بانل والكلادينج واللكسان والشينكو للأسقف والجدران والواجهات.",
         short="ألواح للأسقف والجدران والواجهات بتركيب مرتب.",
         intro=["نوفّر ونركّب الألواح المناسبة لكل استخدام: عزل للأسقف والجدران، أو تجميل للواجهات، أو إضاءة طبيعية للمظلات.",
                "أرسل المقاس والصورة، ونقترح عليك النوع الأنسب."],
         table=("النوع", "مناسب لـ", "ميزته", [
             ("ساندوتش بانل", "الأسقف والجدران والغرف", "عزل حراري وتركيب سريع"),
             ("كلادينج", "واجهات المباني", "شكل عصري وتغطية للواجهة"),
             ("لكسان (بولي كربونات)", "المظلات والممرات", "يسمح بدخول الضوء"),
             ("شينكو", "الأسقف والسواتر", "تغطية اقتصادية")]),
         why=[("اختيار النوع المناسب", "نشرح الفرق ونرشح الأنسب لميزانيتك."),
              ("تركيب بأدوات صحيحة", "تثبيت محكم وتشطيب مرتب."),
              ("قياس دقيق", "لتقليل الهدر وضمان تغطية كاملة."),
              ("سعر مكتوب", "قبل البدء.")],
         faq=[("ما الفرق بين الساندوتش بانل والشينكو؟", "الساندوتش بانل مزدوج بعازل داخلي فيخفف الحرارة، والشينكو لوح مفرد وأرخص."),
              ("هل اللكسان يناسب المظلات؟", "نعم، يسمح بدخول الضوء مع الحماية من المطر."),
              ("هل تنفذون الواجهات بالكلادينج؟", "نعم، بعد المعاينة وتحديد الألواح.")],
         related=["hangars", "contracting", "screens"]),
    dict(slug="contracting", art="build", name="مقاولات وملاحق وترميم",
         title="مقاولات عامة وملاحق وأحواش وترميم في جدة | " + BRAND,
         desc="مقاولات عامة في جدة: بناء ملاحق وأحواش ومجالس وبناء عظم وتسليم مفتاح ودهانات وترميم. معاينة مجانية وعرض سعر مكتوب.",
         h1="مقاولات وملاحق وترميم في جدة",
         lead="أعمال مقاولات وبناء وترميم: بناء ملاحق وأحواش ومجالس، بناء عظم، تسليم مفتاح، دهانات، وترميم المنازل.",
         short="ملاحق وأحواش ومجالس وبناء عظم وتسليم مفتاح ودهانات وترميم.",
         intro=["إضافة إلى أعمال الحدادة والمظلات، ننفذ أعمال مقاولات عامة. تحدثنا عن المشروع، نعاين الموقع، ونعطيك عرضاً مكتوباً بنود الأعمال والمدة.",
                "للأعمال الكبيرة نقسّم العمل إلى مراحل ودفعات واضحة."],
         table=("الخدمة", "الوصف", "", [
             ("مقاولات عامة", "أعمال بناء وتشطيب حسب الطلب", ""),
             ("ملاحق وأحواش", "ملاحق خارجية بالألواح أو الزجاج وأحواش بسور ومظلة", ""),
             ("بناء مجالس", "مجالس وملاحق للضيافة", ""),
             ("بناء عظم وتسليم مفتاح", "من الهيكل حتى التسليم", ""),
             ("دهانات وترميم", "تجديد الجدران والواجهات وإصلاح العيوب", "")]),
         why=[("معاينة وبنود واضحة", "كل بند عمل مكتوب مع مدته."),
              ("تنفيذ على مراحل", "دفعات مرتبطة بسير العمل."),
              ("متابعة في الموقع", "تواصل مباشر أثناء التنفيذ."),
              ("تسليم مرتب", "ننظف الموقع عند التسليم.")],
         faq=[("هل تقدمون عرض سعر مجاني؟", "نعم، المعاينة وعرض السعر مجانيان داخل جدة."),
              ("هل يمكن تقسيم الدفعات؟", "نعم، بحسب مراحل العمل، ونكتبها في الاتفاق."),
              ("هل تنفذون الترميم الصغير؟", "نعم، ننفذ الأعمال الصغيرة والكبيرة."),
              ("هل أحتاج تصريحاً للملحق؟", "قد تختلف الاشتراطات حسب الحي والبلدية، ونوضح لك ما يلزم عند المعاينة.")],
         related=["hangars", "panels", "pergolas"]),
]
SVC = {s["slug"]: s for s in SERVICES}

PAGES_NAV = [("home", "الرئيسية", "/"), ("projects", "أعمالنا", "/projects/"), ("contact", "اتصل بنا", "/contact/")]


# ------------------------------------------------------------------ helpers
def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def wa_link(text="السلام عليكم، أريد عرض سعر"):
    return f"https://wa.me/{WA}?text={quote(text)}"


def icon(name, size=20):
    return f'<svg width="{size}" height="{size}" aria-hidden="true"><use href="#ico-{name}"/></svg>'


SPRITE = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
          '<linearGradient id="g-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe3f2"/><stop offset="1" stop-color="#f4ecd9"/></linearGradient>'
          '<symbol id="ico-phone" viewBox="0 0 24 24"><path fill="currentColor" d="M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></symbol>'
          '<symbol id="ico-wa" viewBox="0 0 24 24"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.600 15L2 22l5.100-1.300A10 10 0 1 0 12 2zm5.200 14c-.2.600-1.300 1.200-1.800 1.200-.5.100-1 .2-3.300-.7-2.800-1.100-4.600-4-4.700-4.200-.1-.2-1.100-1.500-1.100-2.800s.7-2 1-2.300c.2-.3.500-.3.700-.3h.5c.2 0 .4 0 .6.500l.9 2.100c.1.200.1.400 0 .600l-.4.600-.4.500c-.1.100-.3.300-.1.600.2.300.8 1.300 1.800 2.100 1.200 1.100 2.200 1.400 2.500 1.500.3.200.5.100.7-.1l.9-1.100c.2-.3.400-.2.700-.1l2 1c.3.100.5.200.6.300.1.200.1.800-.1 1.400z"/></symbol>'
          '</defs></svg>')


def head(page):
    url = DOMAIN + page["path"]
    robots = '<meta name="robots" content="noindex,nofollow">' if NOINDEX else ""
    ld = "".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in page.get("ld", []))
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(page["title"])}</title>
<meta name="description" content="{esc(page["desc"])}">
<link rel="canonical" href="{url}">
{robots}
<meta property="og:type" content="website">
<meta property="og:locale" content="ar_SA">
<meta property="og:site_name" content="{esc(BRAND)}">
<meta property="og:title" content="{esc(page["title"])}">
<meta property="og:description" content="{esc(page["desc"])}">
<meta property="og:url" content="{url}">
<meta name="theme-color" content="#2b3a47">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css">
{ld}
</head>'''


def header(current):
    def a(slug, label, href):
        cur = ' aria-current="page"' if slug == current else ""
        return f'<a href="{href}"{cur}>{esc(label)}</a>'
    svc = "".join(a(s["slug"], s["name"], f'/{s["slug"]}/') for s in SERVICES)
    top = a("home", "الرئيسية", "/") + '<a href="/#services">خدماتنا</a>' + a("projects", "أعمالنا", "/projects/") + a("contact", "اتصل بنا", "/contact/")
    mobile = a("home", "الرئيسية", "/") + svc + a("projects", "أعمالنا", "/projects/") + a("contact", "اتصل بنا", "/contact/")
    return f'''<header class="top">
 <div class="wrap bar">
  <a class="logo" href="/" aria-label="{esc(BRAND)} - الصفحة الرئيسية">
   <svg width="40" height="40" viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="9" fill="#2b3a47"/><path d="M6 20 L20 9 L34 20 Z" fill="#f2a31b"/><rect x="9" y="20" width="22" height="3" fill="#0e7ea6"/><rect x="10" y="23" width="2.5" height="10" fill="#fff"/><rect x="27.5" y="23" width="2.5" height="10" fill="#fff"/></svg>
   <span>{esc(BRAND)}<small>تركيب وتوريد — جدة</small></span>
  </a>
  <nav class="menu" aria-label="القائمة الرئيسية">{top}</nav>
  <a class="btn btn-call btn-sm" href="tel:{PHONE_TEL}">{icon("phone", 18)}<span>اتصل الآن</span></a>
  <details class="mnav"><summary>القائمة</summary><nav aria-label="قائمة الجوال">{mobile}</nav></details>
 </div>
</header>'''


def footer():
    svc = "".join(f'<a href="/{s["slug"]}/">{esc(s["name"])}</a><br>' for s in SERVICES)
    return f'''<footer>
 <div class="wrap cols">
  <div><b style="color:#fff">{esc(BRAND)}</b>
   <p>مظلات وسواتر وهناجر وبرجولات ومقاولات في جدة، المملكة العربية السعودية.</p>
   <p>العنوان والحي: <span style="color:#f2a31b">(يُضاف العنوان الحقيقي)</span></p>
   <p>الهاتف: <a href="tel:{PHONE_TEL}" dir="ltr">{PHONE_DISPLAY}</a><br>البريد: <a href="mailto:{EMAIL}" dir="ltr">{EMAIL}</a></p></div>
  <div><b style="color:#fff">خدماتنا</b><p>{svc}</p></div>
  <div><b style="color:#fff">روابط</b><p><a href="/">الرئيسية</a><br><a href="/projects/">أعمالنا</a><br><a href="/contact/">اتصل بنا</a><br><a href="{wa_link()}" rel="noopener">واتساب</a><br><a href="{INSTAGRAM}" rel="noopener">انستغرام</a></p></div>
 </div>
 <div class="wrap" style="margin-top:14px;font-size:.85rem;color:#8d99a3">© {YEAR} {esc(BRAND)}</div>
</footer>
<div class="dock">
 <a class="btn btn-call" href="tel:{PHONE_TEL}">{icon("phone")}<span>اتصل الآن</span></a>
 <a class="btn btn-wa" href="{wa_link()}" rel="noopener">{icon("wa")}<span>واتساب</span></a>
</div>
<script src="/assets/site.js" defer></script>'''


def wrap_page(page, body):
    banner = '<div class="note">نموذج أولي للعرض — الصور رسومات توضيحية وسيتم استبدالها بصور أعمالكم الحقيقية</div>' if PREVIEW_BANNER else ""
    return head(page) + f'\n<body>\n{SPRITE}\n{banner}\n{header(page["slug"])}\n<main>\n{body}\n</main>\n{footer()}\n</body>\n</html>\n'


def cta_buttons(msg):
    return (f'<div class="cta"><a class="btn btn-wa" href="{wa_link(msg)}" rel="noopener">{icon("wa")}<span>اطلب عرض سعر</span></a>'
            f'<a class="btn btn-line" href="tel:{PHONE_TEL}">{icon("phone")}<span>اتصال مباشر</span></a></div>')


def faq_block(items, title):
    det = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in items)
    return f'<section class="alt faq"><div class="wrap"><h2>{esc(title)}</h2>{det}</div></section>'


def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def quote_form(default_service=""):
    opts = "".join(f'<option{" selected" if s["name"] == default_service else ""}>{esc(s["name"])}</option>' for s in SERVICES)
    return f'''<form class="quote" data-wa="{WA}">
    <div class="two">
     <label>الاسم<input name="n" autocomplete="name" required></label>
     <label>الحي في جدة<input name="d" required></label>
    </div>
    <label>نوع الخدمة<select name="s">{opts}</select></label>
    <label>تفاصيل إضافية (المقاس، عدد السيارات...)<textarea name="t"></textarea></label>
    <button class="btn btn-wa" type="submit">{icon("wa")}<span>إرسال الطلب عبر واتساب</span></button>
   </form>'''


def hero(crumbs, h1, lead, art, msg, badges):
    b = "".join(f'<li{" class=gold" if i == 0 else ""}>{esc(x)}</li>' for i, x in enumerate(badges))
    art_html = f'<div class="hero-art">{scene(art)}</div>' if art else ""
    grid = "grid" if art else ""
    return f'''<div class="hero"><div class="wrap {grid}">
   <div>{crumbs}<h1>{esc(h1)}</h1><p class="lead">{esc(lead)}</p><ul class="badges">{b}</ul>{cta_buttons(msg)}</div>
   {art_html}
  </div><div style="height:28px"></div></div>'''


def crumbs_html(label):
    return f'<div class="crumbs"><a href="/">الرئيسية</a> / {esc(label)}</div>'


# ------------------------------------------------------------------ page builders
def org_ld():
    return {"@context": "https://schema.org", "@type": "LocalBusiness", "name": BRAND, "url": DOMAIN + "/",
            "telephone": PHONE_TEL, "email": EMAIL, "sameAs": [INSTAGRAM],
            "address": {"@type": "PostalAddress", "addressLocality": "جدة", "addressCountry": "SA"},
            "areaServed": {"@type": "City", "name": "جدة"}}


def build_service(s):
    msg = f"السلام عليكم، أريد عرض سعر {s['name']}"
    th = s["table"]
    head_cells = "".join(f"<th>{esc(x)}</th>" for x in th[:3] if x)
    rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r[:(3 if th[2] else 2)]) + "</tr>" for r in th[3])
    intro = "".join(f"<p>{esc(p)}</p>" for p in s["intro"])
    why = "".join(f"<li><span><b>{esc(a)}</b>{esc(b)}</span></li>" for a, b in s["why"])
    rel = "".join(f'<a href="/{r}/">{esc(SVC[r]["name"])}<span>←</span></a>' for r in s["related"])
    body = f'''{hero(crumbs_html(s["name"]), s["h1"], s["lead"], s["art"], msg, ["معاينة مجانية", "سعر مكتوب قبل التنفيذ", "نخدم كل أحياء جدة"])}
 <section><div class="wrap"><h2>عن الخدمة</h2><div class="sub">{intro}</div>
  <div class="tablewrap" style="margin-top:12px"><table class="cmp"><thead><tr>{head_cells}</tr></thead><tbody>{rows}</tbody></table></div></div></section>
 <section class="alt"><div class="wrap"><h2>لماذا تختارنا</h2><ol class="steps" style="margin-top:14px">{why}</ol></div></section>
 <section><div class="wrap"><div class="price-note"><b>كم السعر؟</b> يعتمد السعر على المساحة والنوع والخامة. أرسل صورة المكان والمقاس عبر واتساب لتصلك تقديرات مبدئية، وتأتي المعاينة المجانية لتثبيت السعر.</div></div></section>
 {faq_block(s["faq"], "أسئلة شائعة")}
 <section><div class="wrap"><h2>خدمات ذات صلة</h2><div class="related" style="margin-top:12px">{rel}</div></div></section>
 <section class="alt"><div class="wrap"><div class="cta-band"><h2>اطلب عرض سعر مجاني</h2><p style="margin:0">أرسل الصورة والمقاس عبر واتساب وسنرد عليك.</p>{cta_buttons(msg)}</div></div></section>'''
    page = dict(slug=s["slug"], path=f'/{s["slug"]}/', title=s["title"], desc=s["desc"],
                ld=[{"@context": "https://schema.org", "@type": "Service", "name": s["h1"], "description": s["desc"],
                     "provider": {"@type": "LocalBusiness", "name": BRAND, "telephone": PHONE_TEL, "url": DOMAIN + "/"},
                     "areaServed": {"@type": "City", "name": "جدة"}}, faq_ld(s["faq"])])
    return page, wrap_page(page, body)


def build_home():
    cards = "".join(
        f'<a class="card" href="/{s["slug"]}/"><div class="art">{scene(s["art"])}</div><div class="body"><h3>{esc(s["name"])}</h3><p>{esc(s["short"])}</p><span class="more">التفاصيل ←</span></div></a>'
        for s in SERVICES)
    chips = "".join(f"<li>{esc(d)}</li>" for d in DISTRICTS)
    faq = [("هل المعاينة مجانية؟", "نعم، المعاينة وعرض السعر مجانيان داخل جدة."),
           ("كم مدة التنفيذ؟", "تختلف حسب المساحة والنوع، ونحدد لك موعداً واضحاً في عرض السعر."),
           ("ما مدة الضمان؟", "الضمان حسب نوع العمل، ويصل إلى ١٠ سنوات في بعض الأعمال، ويُكتب في العرض."),
           ("كيف أعرف السعر؟", "أرسل صورة للمكان والمقاس التقريبي عبر واتساب، ونرد عليك بتقدير مبدئي ثم نعاين ونثبّت السعر.")]
    steps = [("تواصل معنا", "اتصل أو أرسل رسالة واتساب بالصور والمقاسات التقريبية."),
             ("معاينة مجانية", "نزور الموقع ونقيس ونقترح الحل المناسب."),
             ("عرض سعر واضح", "تحصل على سعر مكتوب قبل أي تنفيذ."),
             ("تنفيذ وتسليم", "نركّب في الموعد المتفق عليه ونسلّم مع الضمان.")]
    st = "".join(f"<li><span><b>{esc(a)}</b>{esc(b)}</span></li>" for a, b in steps)
    body = f'''<div class="hero"><div class="wrap grid">
   <div><h1>مظلات وسواتر وهناجر في جدة، تركيب سريع بضمان</h1>
    <p class="lead">نركّب مظلات السيارات والسواتر المنزلية والبرجولات والهناجر في جميع أحياء جدة. معاينة مجانية وعرض سعر واضح قبل البدء.</p>
    <ul class="badges"><li class="gold">ضمان حتى ١٠ سنوات</li><li>معاينة مجانية</li><li>تنفيذ في كل أحياء جدة</li></ul>
    {cta_buttons("السلام عليكم، أريد عرض سعر")}</div>
   <div class="hero-art">{scene("car")}</div></div><div style="height:28px"></div></div>
 <section id="services"><div class="wrap"><h2>خدماتنا</h2><p class="sub">كل ما تحتاجه من مظلات وسواتر وهياكل معدنية، بتنفيذ مرتب وخامات مناسبة لمناخ جدة.</p>
  <div class="cards" style="margin-top:18px">{cards}</div></div></section>
 <section class="alt"><div class="wrap"><h2>نخدم جميع أحياء جدة</h2><p class="sub">نصلك أينما كنت في جدة. اطلب معاينة مجانية لحيّك.</p><ul class="chips" style="margin-top:14px">{chips}</ul></div></section>
 <section><div class="wrap"><h2>كيف نعمل</h2><ol class="steps" style="margin-top:14px">{st}</ol></div></section>
 <section class="alt"><div class="wrap"><h2>أعمالنا وآراء عملائنا</h2><div class="proof">هنا ستظهر صور أعمالكم الحقيقية مع الحي وتاريخ التنفيذ، وآراء عملائكم الحقيقية من خرائط قوقل. لن نضيف آراء غير حقيقية.</div><p style="margin-top:14px"><a class="more" href="/projects/">شاهد صفحة الأعمال ←</a></p></div></section>
 <section><div class="wrap"><h2>اطلب عرض سعر مجاني</h2><p class="sub">املأ البيانات وسيصلنا طلبك عبر واتساب مباشرة.</p><div style="margin-top:14px">{quote_form()}</div></div></section>
 {faq_block(faq, "أسئلة شائعة")}'''
    page = dict(slug="home", path="/", title=BRAND + " | مظلات سيارات وسواتر وهناجر في جدة",
                desc="تركيب مظلات سيارات وسواتر منزلية وهناجر وبرجولات في جدة. معاينة مجانية وعرض سعر عبر واتساب.",
                ld=[org_ld(), faq_ld(faq)])
    return page, wrap_page(page, body)


def build_projects():
    ph = "".join(f'<div class="ph">صورة عمل حقيقية ({i})<br>الحي · التاريخ · نوع العمل</div>' for i in range(1, 10))
    body = f'''{hero(crumbs_html("أعمالنا"), "أعمالنا في جدة", "صور من أعمال نفذناها فعلاً في أحياء جدة.", None, "السلام عليكم، شاهدت أعمالكم وأريد عرض سعر", ["صور حقيقية", "مع الحي والتاريخ"])}
 <section><div class="wrap"><h2>معرض الأعمال</h2><p class="sub">هذه الأماكن محجوزة لصور أعمالكم الحقيقية. تُضاف الصور مع اسم الحي وتاريخ التنفيذ ونوع العمل.</p>
  <div class="gal" style="margin-top:14px">{ph}</div></div></section>
 <section class="alt"><div class="wrap"><h2>آراء العملاء</h2><div class="proof">تُضاف هنا آراء عملائكم الحقيقية فقط (من خرائط قوقل أو رسائل واتساب بموافقتهم).</div></div></section>
 <section><div class="wrap"><div class="cta-band"><h2>هل تريد عملاً مشابهاً؟</h2><p style="margin:0">أرسل الصورة والمقاس عبر واتساب.</p>{cta_buttons("السلام عليكم، أريد عرض سعر")}</div></div></section>'''
    page = dict(slug="projects", path="/projects/", title="أعمالنا في جدة | " + BRAND,
                desc="معرض أعمال مؤسسة جدة للمظلات والسواتر: مظلات وسواتر وهناجر وبرجولات في أحياء جدة.", ld=[])
    return page, wrap_page(page, body)


def build_contact():
    chips = "".join(f"<li>{esc(d)}</li>" for d in DISTRICTS)
    body = f'''{hero(crumbs_html("اتصل بنا"), "اتصل بنا واطلب عرض سعر", "اتصل أو أرسل رسالة واتساب، ونرد عليك بأسرع وقت.", None, "السلام عليكم، أريد عرض سعر", ["معاينة مجانية", "رد سريع"])}
 <section><div class="wrap contact-grid">
  <div><h2>اطلب عرض سعر</h2><p class="sub">املأ البيانات وسيصلنا طلبك عبر واتساب مباشرة.</p><div style="margin-top:14px">{quote_form()}</div></div>
  <div class="info"><h3>بيانات التواصل</h3>
   <p>الهاتف / واتساب: <a href="tel:{PHONE_TEL}" dir="ltr"><b>{PHONE_DISPLAY}</b></a></p>
   <p>البريد: <a href="mailto:{EMAIL}" dir="ltr">{EMAIL}</a></p>
   <p>انستغرام: <a href="{INSTAGRAM}" rel="noopener" dir="ltr">@madlat_jeddah</a></p>
   <p>المدينة: جدة، المملكة العربية السعودية</p>
   <p>العنوان / الحي: <span style="color:#b5710a">(يُضاف العنوان الحقيقي)</span></p>
   <p>أوقات العمل: <span style="color:#b5710a">(تُضاف أوقات العمل)</span></p>
   <h3 style="margin-top:14px">الأحياء التي نخدمها</h3><ul class="chips">{chips}</ul></div>
 </div></section>'''
    page = dict(slug="contact", path="/contact/", title="اتصل بنا | عرض سعر مظلات وسواتر في جدة | " + BRAND,
                desc="اتصل بمؤسسة جدة للمظلات والسواتر أو أرسل طلب عرض سعر عبر واتساب. نخدم جميع أحياء جدة.", ld=[org_ld()])
    return page, wrap_page(page, body)


SITE_JS = '''(function(){
 document.querySelectorAll('form.quote').forEach(function(f){
  f.addEventListener('submit',function(e){
   e.preventDefault();
   var g=function(n){var el=f.elements[n];return el?el.value:''};
   var msg='السلام عليكم، أريد عرض سعر.\\nالاسم: '+g('n')+'\\nالحي: '+g('d')+'\\nالخدمة: '+g('s')+(g('t')?'\\nتفاصيل: '+g('t'):'');
   window.open('https://wa.me/'+f.getAttribute('data-wa')+'?text='+encodeURIComponent(msg),'_blank','noopener');
  });
 });
 var d=document.querySelector('details.mnav');
 if(d){d.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){d.removeAttribute('open')})});}
})();
'''

FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect width="40" height="40" rx="9" fill="#2b3a47"/><path d="M6 20 L20 9 L34 20 Z" fill="#f2a31b"/><rect x="9" y="20" width="22" height="3" fill="#0e7ea6"/><rect x="10" y="23" width="2.5" height="10" fill="#fff"/><rect x="27.5" y="23" width="2.5" height="10" fill="#fff"/></svg>'


def write(path, content):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    pages = [build_home()] + [build_service(s) for s in SERVICES] + [build_projects(), build_contact()]
    assert len(pages) == 10, len(pages)
    urls = []
    for page, html in pages:
        out = os.path.join(root, "index.html") if page["path"] == "/" else os.path.join(root, page["path"].strip("/"), "index.html")
        write(out, html)
        urls.append(DOMAIN + page["path"])
    write(os.path.join(root, "assets", "site.js"), SITE_JS)
    write(os.path.join(root, "assets", "favicon.svg"), FAVICON)
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    write(os.path.join(root, "sitemap.xml"), sm)
    rb = "User-agent: *\nDisallow: /\n" if NOINDEX else f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n"
    write(os.path.join(root, "robots.txt"), rb)
    print("built", len(pages), "pages; NOINDEX =", NOINDEX)


if __name__ == "__main__":
    main()
