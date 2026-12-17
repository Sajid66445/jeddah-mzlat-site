# jeddahmzlat.com (new site)

Static Arabic (RTL) website, 18 pages (home, 11 services, articles index + 3 articles, projects, contact) with dropdown menu and client-side search. No build tools needed except Python 3.

Service pages: car-shades, screens, hangars, pergolas, fences, panels, contracting, tents, landscaping, roof-tiles, emergency-exits. Articles are drafts for the client to review. Counters are not included until real numbers exist.

## Edit and rebuild
1. Edit text, phone, services in `build.py` (top settings and the SERVICES data).
2. Run `python3 build.py` to regenerate every page, `sitemap.xml` and `robots.txt`.

## Before launch (checklist)
- [ ] Replace illustrated placeholders with real photos (projects page first).
- [ ] Add the real address/district and opening hours (footer + contact page).
- [ ] Confirm the 10-year warranty wording and the service types with the client.
- [ ] Add only real client reviews.
- [ ] In `build.py` set `NOINDEX = False` and `PREVIEW_BANNER = False`, run `python3 build.py`.
- [ ] Point the domain to the host, then add the site to Google Search Console and submit `sitemap.xml`.
- [ ] Create the Google Business Profile and link it.

## لوحة التحكم (المرحلة الثانية)

- `/admin/` : تسجيل الدخول، إدارة الأقسام، كتابة المقالات واختيار القسم، رفع الصور، نشر/مسودة.
- صفحات عامة تُبنى تلقائياً من قاعدة البيانات: `/sections/` و `/c/<قسم>/` و `/p/<مقال>/` (ملف `api/page.js`)، مع `sitemap.xml` و `search.json` ديناميكيين.
- الإعداد: 1) مشروع Supabase جديد. 2) تشغيل `supabase/schema.sql` في SQL Editor بعد وضع بريد العميل. 3) إضافة المستخدم في Authentication > Users (Auto confirm) وإيقاف Sign-ups. 4) وضع `supabaseUrl` و `supabaseKey` (publishable فقط) في `site-config.json`.
- لا تضع مفتاح service_role أو secret في المستودع أبداً.
