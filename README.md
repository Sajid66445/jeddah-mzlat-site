# jeddahmzlat.com (new site)

Static Arabic (RTL) website, 10 pages, no build tools needed except Python 3.

Pages: home, car-shades, screens, hangars, pergolas, fences, panels, contracting, projects, contact.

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
