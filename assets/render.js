/* Tiny safe text -> HTML renderer, shared by the admin preview and the public pages. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.JMRender = factory();
})(this, function () {
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function okUrl(u) { return /^https:\/\/[^\s"'<>]+$/.test(u) || /^\/[^\s"'<>]*$/.test(u); }
  function inline(t) {
    t = esc(t);
    t = t.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    t = t.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, function (m, a, u) {
      var raw = u.replace(/&amp;/g, '&');
      return okUrl(raw) ? '<a href="' + u + '" rel="noopener">' + a + '</a>' : m;
    });
    return t;
  }
  function render(text) {
    var blocks = String(text || '').replace(/\r/g, '').split(/\n{2,}/);
    var out = [];
    blocks.forEach(function (b) {
      b = b.trim();
      if (!b) return;
      var img = b.match(/^!\[([^\]]*)\]\(([^)\s]+)\)$/);
      if (img && okUrl(img[2])) {
        out.push('<figure><img src="' + esc(img[2]) + '" alt="' + esc(img[1]) + '" loading="lazy">' + (img[1] ? '<figcaption>' + esc(img[1]) + '</figcaption>' : '') + '</figure>');
        return;
      }
      var lines = b.split('\n');
      if (/^##\s+/.test(lines[0]) && lines.length === 1) { out.push('<h2>' + inline(lines[0].replace(/^##\s+/, '')) + '</h2>'); return; }
      if (/^###\s+/.test(lines[0]) && lines.length === 1) { out.push('<h3>' + inline(lines[0].replace(/^###\s+/, '')) + '</h3>'); return; }
      if (lines.every(function (l) { return /^[-*]\s+/.test(l); })) {
        out.push('<ul>' + lines.map(function (l) { return '<li>' + inline(l.replace(/^[-*]\s+/, '')) + '</li>'; }).join('') + '</ul>');
        return;
      }
      out.push('<p>' + lines.map(inline).join('<br>') + '</p>');
    });
    return out.join('\n');
  }
  return { render: render, esc: esc };
});
