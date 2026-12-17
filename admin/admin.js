(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var CFG = { supabaseUrl: '', supabaseKey: '' };
  var cats = [];
  var SKEY = 'jm_session';

  /* ---------- helpers ---------- */
  function toast(t, err) {
    var el = $('msg'); el.textContent = t; el.className = 'toast' + (err ? ' err' : ''); el.hidden = false;
    clearTimeout(toast.t); toast.t = setTimeout(function () { el.hidden = true; }, 3500);
  }
  function getSess() { try { return JSON.parse(localStorage.getItem(SKEY) || 'null'); } catch (e) { return null; } }
  function setSess(s) { try { if (s) localStorage.setItem(SKEY, JSON.stringify(s)); else localStorage.removeItem(SKEY); } catch (e) {} }
  function slugify(t) {
    var s = String(t || '').toLowerCase().trim().replace(/\s+/g, '-').replace(/[^a-z0-9\u0600-\u06ff-]/g, '').replace(/-+/g, '-').replace(/^-|-$/g, '');
    return s;
  }
  function autoSlug(title, prefix) {
    var latin = String(title || '').toLowerCase().replace(/[^a-z0-9\s-]/g, '').trim().replace(/\s+/g, '-').replace(/-+/g, '-').replace(/^-|-$/g, '');
    return latin.length >= 3 ? latin : prefix + '-' + Date.now().toString(36);
  }

  /* ---------- auth + api ---------- */
  function saveToken(j) {
    setSess({ access_token: j.access_token, refresh_token: j.refresh_token, expires_at: Math.floor(Date.now() / 1000) + (j.expires_in || 3600) - 30 });
  }
  function authCall(grant, body) {
    return fetch(CFG.supabaseUrl + '/auth/v1/token?grant_type=' + grant, {
      method: 'POST', headers: { apikey: CFG.supabaseKey, 'Content-Type': 'application/json' }, body: JSON.stringify(body)
    }).then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error_description || j.msg || 'auth'); return j; }); });
  }
  function token() {
    var s = getSess();
    if (!s) return Promise.reject(new Error('no-session'));
    if (s.expires_at > Date.now() / 1000) return Promise.resolve(s.access_token);
    return authCall('refresh_token', { refresh_token: s.refresh_token }).then(function (j) { saveToken(j); return j.access_token; });
  }
  function api(path, opt) {
    opt = opt || {};
    return token().then(function (tk) {
      var h = { apikey: CFG.supabaseKey, Authorization: 'Bearer ' + tk };
      if (opt.json !== undefined) h['Content-Type'] = 'application/json';
      if (opt.prefer) h.Prefer = opt.prefer;
      return fetch(CFG.supabaseUrl + '/rest/v1/' + path, { method: opt.method || 'GET', headers: h, body: opt.json !== undefined ? JSON.stringify(opt.json) : undefined });
    }).then(function (r) {
      if (r.status === 204) return null;
      return r.text().then(function (t) {
        var j = t ? JSON.parse(t) : null;
        if (!r.ok) { var e = new Error((j && (j.message || j.hint)) || 'db'); e.code = j && j.code; throw e; }
        return j;
      });
    });
  }

  /* ---------- images ---------- */
  function resize(file) {
    return new Promise(function (ok, fail) {
      var img = new Image(), u = URL.createObjectURL(file);
      img.onload = function () {
        var max = 1600, w = img.width, h = img.height, k = Math.min(1, max / Math.max(w, h));
        var c = document.createElement('canvas'); c.width = Math.round(w * k); c.height = Math.round(h * k);
        c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
        URL.revokeObjectURL(u);
        c.toBlob(function (b) { b ? ok(b) : fail(new Error('img')); }, 'image/jpeg', 0.85);
      };
      img.onerror = function () { fail(new Error('img')); };
      img.src = u;
    });
  }
  function upload(file) {
    toast('جاري رفع الصورة...');
    return Promise.all([resize(file), token()]).then(function (r) {
      var d = new Date(), name = d.getFullYear() + '/' + (d.getMonth() + 1) + '/' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6) + '.jpg';
      return fetch(CFG.supabaseUrl + '/storage/v1/object/media/' + name, {
        method: 'POST', headers: { apikey: CFG.supabaseKey, Authorization: 'Bearer ' + r[1], 'Content-Type': 'image/jpeg', 'x-upsert': 'false' }, body: r[0]
      }).then(function (res) {
        if (!res.ok) throw new Error('upload');
        return CFG.supabaseUrl + '/storage/v1/object/public/media/' + name;
      });
    });
  }

  /* ---------- views ---------- */
  var views = ['login', 'posts', 'cats', 'edit'];
  function show(v) {
    views.forEach(function (n) { $('v-' + n).hidden = n !== v; });
    $('v-app').hidden = v === 'login';
    document.querySelectorAll('[data-tab]').forEach(function (a) { a.className = a.getAttribute('data-tab') === (v === 'edit' ? 'posts' : v) ? 'on' : ''; });
    window.scrollTo(0, 0);
  }
  function catName(id) { var c = cats.filter(function (x) { return x.id === id; })[0]; return c ? c.name : '—'; }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }

  function loadCats() {
    return api('categories?select=*&order=sort.asc,name.asc').then(function (r) { cats = r; });
  }

  function viewPosts() {
    show('posts');
    var box = $('post-list'); box.textContent = 'جاري التحميل...';
    Promise.all([loadCats(), api('posts?select=id,title,slug,published,category_id,updated_at&order=created_at.desc')]).then(function (r) {
      box.textContent = '';
      if (!r[1].length) box.appendChild(el('p', 'muted', 'لا توجد مقالات بعد. اضغط «مقال جديد».'));
      r[1].forEach(function (p) {
        var it = el('div', 'item'), t = el('div', 't'), b = el('b', null, p.title);
        var bd = el('span', 'badge' + (p.published ? ' on' : ''), p.published ? 'منشور' : 'مسودة'); b.appendChild(bd);
        t.appendChild(b); t.appendChild(el('small', null, catName(p.category_id)));
        var act = el('div', 'act');
        var ed = el('a', 'btn ghost', 'تعديل'); ed.href = '#post/' + p.id; act.appendChild(ed);
        if (p.published) { var v = el('a', 'btn ghost', 'عرض'); v.href = '/p/' + encodeURIComponent(p.slug) + '/'; v.target = '_blank'; v.rel = 'noopener'; act.appendChild(v); }
        var del = el('button', 'btn danger', 'حذف'); del.type = 'button';
        del.onclick = function () { if (confirm('حذف المقال «' + p.title + '» نهائياً؟')) api('posts?id=eq.' + p.id, { method: 'DELETE' }).then(function () { toast('تم الحذف'); viewPosts(); }).catch(fail); };
        act.appendChild(del);
        it.appendChild(t); it.appendChild(act); box.appendChild(it);
      });
    }).catch(fail);
  }

  function viewCats() {
    show('cats');
    resetCat();
    var box = $('cat-list'); box.textContent = 'جاري التحميل...';
    Promise.all([loadCats(), api('posts?select=category_id')]).then(function (r) {
      var n = {}; r[1].forEach(function (p) { n[p.category_id] = (n[p.category_id] || 0) + 1; });
      box.textContent = '';
      cats.forEach(function (c) {
        var it = el('div', 'item'), t = el('div', 't'), b = el('b', null, c.name);
        t.appendChild(b); t.appendChild(el('small', null, '/c/' + c.slug + '/  ·  ' + (n[c.id] || 0) + ' مقال'));
        var act = el('div', 'act');
        var ed = el('button', 'btn ghost', 'تعديل'); ed.type = 'button'; ed.onclick = function () { fillCat(c); };
        var del = el('button', 'btn danger', 'حذف'); del.type = 'button';
        del.onclick = function () {
          if (n[c.id]) return toast('لا يمكن حذف قسم فيه مقالات. انقل المقالات أولاً.', true);
          if (confirm('حذف القسم «' + c.name + '»؟')) api('categories?id=eq.' + c.id, { method: 'DELETE' }).then(function () { toast('تم الحذف'); viewCats(); }).catch(fail);
        };
        act.appendChild(ed); act.appendChild(del); it.appendChild(t); it.appendChild(act); box.appendChild(it);
      });
    }).catch(fail);
  }
  function resetCat() { $('f-cat').reset(); $('c-id').value = ''; $('cat-title').textContent = 'قسم جديد'; $('c-sort').value = cats.length + 1; }
  function fillCat(c) {
    $('c-id').value = c.id; $('c-name').value = c.name; $('c-slug').value = c.slug; $('c-desc').value = c.description || ''; $('c-sort').value = c.sort;
    $('cat-title').textContent = 'تعديل القسم'; $('c-name').focus(); $('f-cat').scrollIntoView();
  }
  $('c-cancel').onclick = resetCat;
  $('f-cat').onsubmit = function (e) {
    e.preventDefault();
    var id = $('c-id').value, name = $('c-name').value.trim();
    var slug = slugify($('c-slug').value) || autoSlug(name, 'section');
    var row = { name: name, slug: slug, description: $('c-desc').value.trim(), sort: parseInt($('c-sort').value, 10) || 0 };
    (id ? api('categories?id=eq.' + id, { method: 'PATCH', json: row }) : api('categories', { method: 'POST', json: row }))
      .then(function () { toast('تم حفظ القسم'); viewCats(); }).catch(function (er) { fail(er.code === '23505' ? new Error('رابط القسم مستخدم، غيّره.') : er); });
  };

  /* ---------- post editor ---------- */
  var cover = null;
  function setCover(u) {
    cover = u || null; var p = $('p-cover-prev'); p.textContent = '';
    if (cover) { var i = document.createElement('img'); i.src = cover; i.alt = ''; p.appendChild(i); } else p.textContent = 'بدون صورة';
    $('p-cover-del').hidden = !cover;
  }
  function viewEdit(id) {
    show('edit');
    $('f-post').reset(); $('p-id').value = ''; $('p-prev').hidden = true; $('p-view').hidden = true; setCover(null);
    $('e-title').textContent = id === 'new' ? 'مقال جديد' : 'تعديل المقال';
    loadCats().then(function () {
      var sel = $('p-cat'); sel.textContent = '';
      cats.forEach(function (c) { var o = el('option', null, c.name); o.value = c.id; sel.appendChild(o); });
      if (id === 'new') return;
      return api('posts?select=*&id=eq.' + id).then(function (r) {
        var p = r[0]; if (!p) return toast('المقال غير موجود', true);
        $('p-id').value = p.id; $('p-title').value = p.title; $('p-cat').value = p.category_id; $('p-excerpt').value = p.excerpt || '';
        $('p-body').value = p.body || ''; $('p-slug').value = p.slug; $('p-pub').checked = p.published; setCover(p.cover_url);
        if (p.published) { $('p-view').href = '/p/' + encodeURIComponent(p.slug) + '/'; $('p-view').hidden = false; }
      });
    }).catch(fail);
  }
  function insertAtCursor(txt) {
    var t = $('p-body'), s = t.selectionStart || 0, e = t.selectionEnd || 0;
    t.value = t.value.slice(0, s) + txt + t.value.slice(e); t.focus(); t.selectionStart = t.selectionEnd = s + txt.length;
  }
  document.querySelectorAll('[data-ins]').forEach(function (b) {
    b.onclick = function () {
      var k = b.getAttribute('data-ins'), t = $('p-body'), sel = t.value.slice(t.selectionStart, t.selectionEnd);
      if (k === 'h2') insertAtCursor('\n\n## ' + (sel || 'عنوان فرعي') + '\n\n');
      if (k === 'b') insertAtCursor('**' + (sel || 'نص غامق') + '**');
      if (k === 'ul') insertAtCursor('\n\n- بند أول\n- بند ثان\n- بند ثالث\n\n');
    };
  });
  $('b-prev').onclick = function () { var p = $('p-prev'); p.hidden = !p.hidden; if (!p.hidden) p.innerHTML = window.JMRender.render($('p-body').value) || '<p class="muted">لا يوجد نص بعد.</p>'; };
  $('p-img-file').onchange = function (e) {
    var f = e.target.files[0]; e.target.value = ''; if (!f) return;
    upload(f).then(function (u) { insertAtCursor('\n\n![وصف الصورة](' + u + ')\n\n'); toast('تم رفع الصورة وإدراجها'); }).catch(fail);
  };
  $('p-cover-file').onchange = function (e) {
    var f = e.target.files[0]; e.target.value = ''; if (!f) return;
    upload(f).then(function (u) { setCover(u); toast('تم رفع صورة الغلاف'); }).catch(fail);
  };
  $('p-cover-del').onclick = function () { setCover(null); };
  $('f-post').onsubmit = function (e) {
    e.preventDefault();
    var id = $('p-id').value, title = $('p-title').value.trim(), pub = $('p-pub').checked;
    var row = { title: title, category_id: $('p-cat').value, excerpt: $('p-excerpt').value.trim(), body: $('p-body').value, cover_url: cover,
      slug: slugify($('p-slug').value) || autoSlug(title, 'post'), published: pub, updated_at: new Date().toISOString() };
    var go;
    if (id) {
      go = pub ? api('posts?select=published_at&id=eq.' + id).then(function (r) { if (!r[0] || !r[0].published_at) row.published_at = new Date().toISOString(); }) : Promise.resolve();
      go = go.then(function () { return api('posts?id=eq.' + id, { method: 'PATCH', json: row }); });
    } else {
      if (pub) row.published_at = new Date().toISOString();
      go = api('posts', { method: 'POST', json: row, prefer: 'return=representation' });
    }
    go.then(function () { toast(pub ? 'تم الحفظ والنشر' : 'تم الحفظ كمسودة'); location.hash = '#posts'; })
      .catch(function (er) { fail(er.code === '23505' ? new Error('رابط المقال مستخدم، غيّره.') : er); });
  };

  /* ---------- routing / boot ---------- */
  function fail(er) {
    var m = String(er && er.message || er);
    if (m === 'no-session' || /JWT|expired/i.test(m)) { setSess(null); return route(); }
    toast('حدث خطأ: ' + m, true);
  }
  function route() {
    if (!getSess()) return show('login');
    var h = location.hash.replace(/^#/, '');
    if (h.indexOf('post/') === 0) return viewEdit(h.slice(5));
    if (h === 'cats') return viewCats();
    viewPosts();
  }
  window.addEventListener('hashchange', route);
  $('b-out').onclick = function () { setSess(null); location.hash = ''; route(); };
  $('f-login').onsubmit = function (e) {
    e.preventDefault();
    authCall('password', { email: $('l-email').value.trim(), password: $('l-pass').value }).then(function (j) {
      saveToken(j);
      return fetch(CFG.supabaseUrl + '/rest/v1/rpc/is_admin', { method: 'POST', headers: { apikey: CFG.supabaseKey, Authorization: 'Bearer ' + j.access_token, 'Content-Type': 'application/json' }, body: '{}' })
        .then(function (r) { return r.json(); }).then(function (ok) {
          if (ok !== true) { setSess(null); throw new Error('هذا الحساب غير مصرح له بالدخول.'); }
          $('l-pass').value = ''; route();
        });
    }).catch(function (er) { toast(/Invalid login/i.test(er.message) ? 'البريد أو كلمة المرور غير صحيحة' : er.message, true); });
  };
  fetch('/site-config.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (c) {
    CFG = c;
    if (!CFG.supabaseUrl || !CFG.supabaseKey) { show('login'); $('f-login').hidden = true; toast('قاعدة البيانات غير مربوطة بعد.', true); return; }
    CFG.supabaseUrl = CFG.supabaseUrl.replace(/\/$/, '');
    route();
  }).catch(function () { toast('تعذر تحميل الإعدادات', true); });
})();
