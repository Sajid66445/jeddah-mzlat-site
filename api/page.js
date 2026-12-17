// Serverless pages: /sections/ , /c/<slug>/ , /p/<slug>/ , /sitemap.xml , /search.json
// No dependencies. Reads the public Supabase REST API (publishable key only).
const L = require('./_layout.json');
const R = require('../assets/render.js');
const CFG = require('../site-config.json');

const URL_ = (process.env.SUPABASE_URL || CFG.supabaseUrl || '').replace(/\/$/, '');
const KEY = process.env.SUPABASE_KEY || CFG.supabaseKey || '';
const esc = R.esc;

async function q(path) {
  if (!URL_ || !KEY) throw new Error('not-configured');
  const r = await fetch(URL_ + '/rest/v1/' + path, { headers: { apikey: KEY, Authorization: 'Bearer ' + KEY } });
  if (!r.ok) throw new Error('db-' + r.status);
  return r.json();
}

function fmtDate(d) {
  try { return new Date(d).toISOString().slice(0, 10); } catch (e) { return ''; }
}

function cta(msg) { return L.cta.split('%40%40MSG%40%40').join(encodeURIComponent(msg)); }

function layout(page, body) {
  const url = L.domain + page.path;
  let h = L.head
    .split('@@TITLE@@').join(esc(page.title))
    .split('@@DESC@@').join(esc(page.desc))
    .split('@@PATH@@').join(page.path)
    .split('@@LD@@').join((page.ld || []).map(o => '<script type="application/ld+json">' + JSON.stringify(o).replace(/</g, '\\u003c') + '</script>').join(''));
  if (page.noindex && !/noindex/.test(h)) h = h.replace('</head>', '<meta name="robots" content="noindex,nofollow">\n</head>');
  return h + L.pre + body + L.post;
}

function crumbs(items) {
  return '<div class="crumbs"><a href="/">الرئيسية</a>' + items.map(i => ' / ' + (i[1] ? '<a href="' + i[1] + '">' + esc(i[0]) + '</a>' : esc(i[0]))).join('') + '</div>';
}

function card(p, cat) {
  const img = p.cover_url ? '<div class="art"><img src="' + esc(p.cover_url) + '" alt="' + esc(p.title) + '" loading="lazy"></div>' : '';
  return '<a class="card" href="/p/' + encodeURIComponent(p.slug) + '/">' + img + '<div class="body"><h3>' + esc(p.title) + '</h3>' +
    (cat ? '<p style="font-size:.85rem;color:#7a858f;margin:0 0 .4em">' + esc(cat.name) + '</p>' : '') +
    '<p>' + esc(p.excerpt || '') + '</p><span class="more">اقرأ المقال ←</span></div></a>';
}

const POST_LIST = 'slug,title,excerpt,cover_url,published_at,category_id';

async function sectionsPage() {
  const [cats, posts] = await Promise.all([
    q('categories?select=*&order=sort.asc,name.asc'),
    q('posts?select=' + POST_LIST + '&published=eq.true&order=published_at.desc&limit=60')]);
  const byId = {}; cats.forEach(c => byId[c.id] = c);
  const count = {}; posts.forEach(p => count[p.category_id] = (count[p.category_id] || 0) + 1);
  const catCards = cats.map(c => '<a class="card" href="/c/' + encodeURIComponent(c.slug) + '/"><div class="body"><h3>' + esc(c.name) + '</h3><p>' + esc(c.description) + '</p><span class="more">' + (count[c.id] || 0) + ' مقال ←</span></div></a>').join('');
  const latest = posts.slice(0, 9).map(p => card(p, byId[p.category_id])).join('');
  const page = { path: '/sections/', title: 'الأقسام والمقالات | ' + L.brand, desc: 'أقسام ومقالات عن المظلات والسواتر والساندوتش بانل والهناجر في جدة.' };
  const body = '<div class="hero"><div class="wrap">' + crumbs([['الأقسام']]) + '<h1>الأقسام</h1><p class="lead">اختر القسم الذي يهمك.</p></div><div style="height:24px"></div></div>' +
    '<section><div class="wrap"><div class="cards c3">' + catCards + '</div></div></section>' +
    (latest ? '<section class="alt"><div class="wrap"><h2>أحدث المقالات</h2><div class="cards c3" style="margin-top:14px">' + latest + '</div></div></section>' : '');
  return { status: 200, html: layout(page, body) };
}

async function categoryPage(slug) {
  const cats = await q('categories?select=*&slug=eq.' + encodeURIComponent(slug) + '&limit=1');
  if (!cats.length) return notFound();
  const c = cats[0];
  const posts = await q('posts?select=' + POST_LIST + '&published=eq.true&category_id=eq.' + c.id + '&order=published_at.desc');
  const page = { path: '/c/' + encodeURIComponent(c.slug) + '/', title: c.name + ' | ' + L.brand, desc: c.description || (c.name + ' في جدة'),
    ld: [{ '@context': 'https://schema.org', '@type': 'CollectionPage', name: c.name, url: L.domain + '/c/' + encodeURIComponent(c.slug) + '/' }] };
  const list = posts.length ? '<div class="cards c3" style="margin-top:14px">' + posts.map(p => card(p)).join('') + '</div>' : '<p style="margin-top:14px">لا توجد مقالات في هذا القسم بعد.</p>';
  const body = '<div class="hero"><div class="wrap">' + crumbs([['الأقسام', '/sections/'], [c.name]]) + '<h1>' + esc(c.name) + '</h1><p class="lead">' + esc(c.description) + '</p></div><div style="height:24px"></div></div>' +
    '<section><div class="wrap"><h2>مقالات ' + esc(c.name) + '</h2>' + list + '</div></section>' +
    '<section class="alt"><div class="wrap"><div class="cta-band"><h2>اطلب عرض سعر مجاني</h2><p style="margin:0">أرسل الصورة والمقاس عبر واتساب وسنرد عليك.</p>' + cta('السلام عليكم، أريد عرض سعر ' + c.name) + '</div></div></section>';
  return { status: 200, html: layout(page, body) };
}

async function postPage(slug) {
  const rows = await q('posts?select=*&published=eq.true&slug=eq.' + encodeURIComponent(slug) + '&limit=1');
  if (!rows.length) return notFound();
  const p = rows[0];
  const cats = await q('categories?select=*&id=eq.' + p.category_id + '&limit=1');
  const c = cats[0] || { name: 'الأقسام', slug: '' };
  const path = '/p/' + encodeURIComponent(p.slug) + '/';
  const desc = p.excerpt || p.title;
  const page = { path, title: p.title + ' | ' + L.brand, desc,
    ld: [{ '@context': 'https://schema.org', '@type': 'Article', headline: p.title, description: desc, datePublished: p.published_at || p.created_at,
      dateModified: p.updated_at, image: p.cover_url || undefined, author: { '@type': 'Organization', name: L.brand },
      publisher: { '@type': 'Organization', name: L.brand }, mainEntityOfPage: L.domain + path }] };
  const cover = p.cover_url ? '<img class="cover" src="' + esc(p.cover_url) + '" alt="' + esc(p.title) + '">' : '';
  const body = '<div class="hero"><div class="wrap">' + crumbs([['الأقسام', '/sections/'], [c.name, c.slug ? '/c/' + encodeURIComponent(c.slug) + '/' : null]]) + '<h1>' + esc(p.title) + '</h1>' +
    (p.excerpt ? '<p class="lead">' + esc(p.excerpt) + '</p>' : '') + '<p style="color:#c4d0db;margin:0">' + fmtDate(p.published_at || p.created_at) + '</p></div><div style="height:24px"></div></div>' +
    '<section><div class="wrap article">' + cover + R.render(p.body) + '</div></section>' +
    '<section class="alt"><div class="wrap"><div class="cta-band"><h2>اطلب عرض سعر مجاني</h2><p style="margin:0">أرسل الصورة والمقاس عبر واتساب وسنرد عليك.</p>' + cta('السلام عليكم، قرأت مقالتكم "' + p.title + '" وأريد عرض سعر') + '</div></div></section>';
  return { status: 200, html: layout(page, body) };
}

function notFound() {
  const page = { path: '/404/', title: 'الصفحة غير موجودة | ' + L.brand, desc: 'الصفحة المطلوبة غير موجودة.', noindex: true };
  const body = '<section><div class="wrap" style="padding-block:60px;text-align:center"><h1>الصفحة غير موجودة</h1><p><a class="more" href="/">العودة للرئيسية ←</a></p></div></section>';
  return { status: 404, html: layout(page, body), nocache: true };
}

async function sitemap() {
  let dyn = [];
  try {
    const [cats, posts] = await Promise.all([q('categories?select=slug'), q('posts?select=slug,updated_at&published=eq.true')]);
    dyn = cats.map(c => [L.domain + '/c/' + encodeURIComponent(c.slug) + '/', null]).concat(posts.map(p => [L.domain + '/p/' + encodeURIComponent(p.slug) + '/', fmtDate(p.updated_at)]));
  } catch (e) { /* static only */ }
  const all = L.static_urls.map(u => [u, null]).concat([[L.domain + '/sections/', null]], dyn);
  const xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    all.map(([u, m]) => '<url><loc>' + esc(u) + '</loc>' + (m ? '<lastmod>' + m + '</lastmod>' : '') + '</url>').join('\n') + '\n</urlset>\n';
  return { status: 200, body: xml, type: 'application/xml; charset=utf-8' };
}

async function searchJson() {
  let extra = [];
  try {
    const [cats, posts] = await Promise.all([q('categories?select=slug,name,description'), q('posts?select=slug,title,excerpt&published=eq.true')]);
    extra = cats.map(c => ({ t: c.name, d: c.description, u: '/c/' + encodeURIComponent(c.slug) + '/' })).concat(posts.map(p => ({ t: p.title, d: p.excerpt, u: '/p/' + encodeURIComponent(p.slug) + '/' })));
  } catch (e) { /* static only */ }
  return { status: 200, body: JSON.stringify(L.search.concat(extra)), type: 'application/json; charset=utf-8' };
}

module.exports = async (req, res) => {
  const t = String((req.query && req.query.t) || '');
  const s = String((req.query && req.query.s) || '');
  try {
    let out;
    if (t === 'sm') out = await sitemap();
    else if (t === 'sj') out = await searchJson();
    else if (t === 'c') out = await categoryPage(s);
    else if (t === 'p') out = await postPage(s);
    else out = await sectionsPage();
    res.statusCode = out.status;
    res.setHeader('Content-Type', out.type || 'text/html; charset=utf-8');
    res.setHeader('Cache-Control', out.nocache ? 'no-store' : 'public, s-maxage=60, stale-while-revalidate=600');
    res.end(out.html || out.body);
  } catch (e) {
    res.statusCode = 503;
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    res.setHeader('Cache-Control', 'no-store');
    res.end(layout({ path: '/', title: 'الموقع قيد التجهيز | ' + L.brand, desc: '', noindex: true },
      '<section><div class="wrap" style="padding-block:60px;text-align:center"><h1>هذا القسم قيد التجهيز</h1><p><a class="more" href="/">العودة للرئيسية ←</a></p></div></section>'));
  }
};
