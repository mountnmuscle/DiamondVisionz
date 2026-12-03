/* Diamond Visionz effects.js — one IIFE. Menu, reveal, gallery filter, lightbox, form stamping. */
(function () {
  'use strict';
  var d = document, root = d.documentElement;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  root.classList.add('js');

  /* ---------- mobile menu (menu is a sibling of the header, not inside the nav) ---------- */
  var burger = d.querySelector('.burger'), menu = d.getElementById('mobile-menu');
  function setMenu(open) {
    if (!burger || !menu) return;
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    menu.hidden = !open;
    d.body.classList.toggle('locked', open);
  }
  if (burger && menu) {
    burger.addEventListener('click', function (e) {
      e.stopPropagation();
      setMenu(burger.getAttribute('aria-expanded') !== 'true');
    });
    menu.addEventListener('click', function (e) {
      e.stopPropagation();
      if (e.target.closest('a')) setMenu(false);
    });
    d.addEventListener('click', function () { if (!menu.hidden) setMenu(false); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) { setMenu(false); burger.focus(); } });
    window.addEventListener('resize', function () { if (window.innerWidth > 960 && !menu.hidden) setMenu(false); });
  }

  /* ---------- scroll reveal ---------- */
  var rev = d.querySelectorAll('.reveal');
  if (reduce || !('IntersectionObserver' in window)) {
    rev.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (ents) {
      ents.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    rev.forEach(function (el) { io.observe(el); });
    // safety net: never leave content invisible
    setTimeout(function () { rev.forEach(function (el) { el.classList.add('in'); }); }, 4000);
  }

  /* ---------- gallery filter ---------- */
  d.querySelectorAll('.filters').forEach(function (bar) {
    var grid = bar.nextElementSibling;
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('.fbtn'); if (!b) return;
      var f = b.getAttribute('data-filter');
      bar.querySelectorAll('.fbtn').forEach(function (x) { var on = x === b; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on ? 'true' : 'false'); });
      grid.querySelectorAll('.tile').forEach(function (t) {
        t.hidden = !(f === 'all' || t.getAttribute('data-cat') === f);
        if (!t.hidden) t.classList.add('in');
      });
    });
  });

  /* ---------- lightbox ---------- */
  var lb = d.getElementById('lb');
  if (lb) {
    var img = lb.querySelector('.lb-img'), list = [], idx = 0, opener = null;
    function visible() { return Array.prototype.filter.call(d.querySelectorAll('.tile'), function (t) { return !t.hidden; }); }
    function show(i) {
      idx = (i + list.length) % list.length;
      var t = list[idx];
      img.src = t.getAttribute('data-full');
      img.alt = t.getAttribute('data-alt') || '';
    }
    function open(t) { list = visible(); opener = t; show(list.indexOf(t)); lb.hidden = false; d.body.classList.add('locked'); lb.querySelector('.lb-x').focus(); }
    function close() { lb.hidden = true; img.removeAttribute('src'); d.body.classList.remove('locked'); if (opener) opener.focus(); }
    d.addEventListener('click', function (e) { var t = e.target.closest('.tile'); if (t) open(t); });
    lb.querySelector('.lb-x').addEventListener('click', close);
    lb.querySelector('.lb-prev').addEventListener('click', function (e) { e.stopPropagation(); show(idx - 1); });
    lb.querySelector('.lb-next').addEventListener('click', function (e) { e.stopPropagation(); show(idx + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    d.addEventListener('keydown', function (e) {
      if (lb.hidden) return;
      if (e.key === 'Escape') close();
      else if (e.key === 'ArrowLeft') show(idx - 1);
      else if (e.key === 'ArrowRight') show(idx + 1);
    });
    var sx = null;
    lb.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) {
      if (sx === null) return; var dx = e.changedTouches[0].clientX - sx; sx = null;
      if (Math.abs(dx) > 50) show(idx + (dx < 0 ? 1 : -1));
    });
  }

  /* ---------- package buttons preselect the service ---------- */
  d.addEventListener('click', function (e) {
    var a = e.target.closest('[data-pick]'); if (!a) return;
    var name = a.getAttribute('data-pick'), f = d.getElementById('book-form');
    if (!f) return;
    var sel = f.querySelector('select[name="service"]');
    if (sel && Array.prototype.some.call(sel.options, function (o) { return o.value === name; })) sel.value = name;
  });

  /* ---------- form stamping: thanks redirect, page, lead source (30-day memory) ---------- */
  var store = { get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
                set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
  var qs = new URLSearchParams(location.search), tags = [];
  ['ref', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid'].forEach(function (k) { if (qs.get(k)) tags.push(k + '=' + qs.get(k)); });
  var now = Date.now(), saved = null;
  try { saved = JSON.parse(store.get('dv_src') || 'null'); } catch (e) { saved = null; }
  if (saved && now - saved.t > 30 * 864e5) saved = null;
  var ext = '';
  try { if (d.referrer && new URL(d.referrer).host !== location.host) ext = new URL(d.referrer).host.replace(/^www\./, ''); } catch (e) {}
  if (tags.length || (ext && !saved)) {
    saved = { t: now, utm: tags.join('&'), src: qs.get('ref') || qs.get('utm_source') || ext || 'direct', land: location.pathname };
    store.set('dv_src', JSON.stringify(saved));
  }
  var today = new Date(); today.setMinutes(today.getMinutes() - today.getTimezoneOffset());
  var minDate = today.toISOString().slice(0, 10);
  d.querySelectorAll('form[data-form]').forEach(function (f) {
    var nx = f.querySelector('[data-next]');
    if (nx && /^https?:$/.test(location.protocol)) nx.value = new URL('thanks.html', location.href).href;
    var pg = f.querySelector('[data-page]'); if (pg) pg.value = location.pathname;
    var sr = f.querySelector('[data-src]'); if (sr) sr.value = saved ? saved.src : (ext || 'direct');
    var ut = f.querySelector('[data-utm]'); if (ut) ut.value = saved ? (saved.utm + (saved.land ? ' landing=' + saved.land : '')) : '';
    f.querySelectorAll('[data-mindate]').forEach(function (dt) { dt.min = minDate; });
    f.addEventListener('submit', function () {
      var b = f.querySelector('button[type="submit"]');
      if (b) { b.disabled = true; b.textContent = 'Sending…'; }
    });
  });

  window.addEventListener('pageshow', function () {
    d.querySelectorAll('form[data-form] button[type="submit"]').forEach(function (b) { b.disabled = false; b.textContent = 'Request My Date'; });
  });

  /* ---------- footer year ---------- */
  d.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
