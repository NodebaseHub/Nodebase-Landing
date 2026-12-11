/* Café Hoppers v3 · analytics + small interactions. No inline scripts (CSP-friendly).
   Measurement plan: docs/GA4-Measurement-Plan.md. v2.2 event names are kept so reports continue (ADR-006). */
(function () {
  var GA = document.documentElement.getAttribute('data-ga4');
  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  window.gtag = gtag;

  // ---- Page context, sent with every event so any report can be split by it ----
  var body = document.body;
  var PAGE = body.getAttribute('data-page') || 'page';   // home, curators, curator, picks, gatherings, about, contact, privacy, notfound
  var LANG = /^zh/.test(document.documentElement.lang) ? 'zh' : 'en';
  var CURATOR = body.getAttribute('data-curator') || '';
  var GROUP = { home: 'Home', curators: 'People', curator: 'People', picks: 'Places', gatherings: 'Gatherings',
                about: 'About', contact: 'Contact', privacy: 'Legal', notfound: 'Not found' }[PAGE] || 'Other';

  // Owner opt-out: open any page with ?notrack=1 once on a device to stop it being counted (?notrack=0 undoes it).
  var NOTRACK = false;
  try {
    var nt = new URLSearchParams(location.search).get('notrack');
    if (nt === '1') localStorage.setItem('ch_notrack', '1');
    if (nt === '0') localStorage.removeItem('ch_notrack');
    NOTRACK = localStorage.getItem('ch_notrack') === '1';
  } catch (e) {}
  // Only the live domain reports to GA4, so previews and local tests don't pollute the data.
  var LIVE = /(^|\.)nodebasehub\.com$/.test(location.hostname);
  var cfg = { content_group: GROUP, page_type: PAGE, page_lang: LANG };
  if (CURATOR) cfg.curator_name = CURATOR;
  if (GA && LIVE && !NOTRACK) { gtag('js', new Date()); gtag('config', GA, cfg); }

  function send(name, params) {
    params = params || {};
    params.page_type = PAGE; params.page_lang = LANG;
    if (CURATOR && !params.curator_name) params.curator_name = CURATOR;
    for (var k in params) if (params[k] === '' || params[k] == null) delete params[k];
    if (!NOTRACK) { try { gtag('event', name, params); } catch (e) {} }
    if (window.CH_DEBUG) console.log('[ga]', name, JSON.stringify(params));
  }
  function sectionOf(el) {
    if (el.closest('header')) return 'header';
    if (el.closest('footer')) return 'footer';
    var s = el.closest('section');
    return s ? (s.getAttribute('aria-labelledby') || s.id || 'section') : 'main';
  }
  function gaParams(el) {
    var p = {};
    Array.prototype.forEach.call(el.attributes, function (at) {
      if (at.name.indexOf('data-ga-') === 0) p[at.name.slice(8).replace(/-/g, '_')] = at.value;
    });
    return p;
  }

  // ---- Browse mode: do visitors explore by place or by person? ----
  var MODE = { curator_profile_click: 'people', area_jump_click: 'location',
               cafe_card_click: 'cafe', get_directions_click: 'cafe', discovery_directions_click: 'cafe' };
  function pathMode(href) {
    var t = (href || '').replace(/^https?:\/\/[^/]+/, '').replace(/^\/(zh\/)?/, '');
    return /^curators\//.test(t) ? 'people' : /^picks\//.test(t) ? 'location' : '';
  }
  function noteMode(mode, via) {   // the first choice of the visit, once per session
    if (mode !== 'people' && mode !== 'location') return;
    try { if (sessionStorage.getItem('ch_mode')) return; sessionStorage.setItem('ch_mode', mode); } catch (e) {}
    send('browse_mode_start', { browse_mode: mode, via: via });
  }

  // ---- Every click on the site is recorded ----
  document.addEventListener('click', function (e) {
    var el = e.target.closest('[data-ga]');
    var a = e.target.closest('a');
    if (el) {                                   // named events (v2.2 names kept)
      var ev = el.getAttribute('data-ga'), p = gaParams(el);
      p.link_location = sectionOf(el);
      var mode = MODE[ev] || (a ? pathMode(a.getAttribute('href')) : '');
      if (mode) p.browse_mode = mode;
      send(ev, p); noteMode(mode, ev);
      return;
    }
    if (!a) return;
    var href = a.getAttribute('href') || '', sec = sectionOf(a);
    var text = (a.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60);
    var m = pathMode(href);
    if (a.closest('.nav')) {
      send('nav_click', { nav_item: href.replace(/^\/(zh\/)?/, '').replace(/\/$/, '') || 'home', link_location: sec, browse_mode: m });
      noteMode(m, 'nav_click');
    } else if (href.charAt(0) === '/' || href.charAt(0) === '#') {
      send('internal_link_click', { link_url: href, link_text: text, link_location: sec, browse_mode: m });
      noteMode(m, 'internal_link_click');
    } else if (/^mailto:/.test(href)) {
      send('email_click', { link_location: sec });
    }
    // Links to other websites are also recorded by GA4 Enhanced Measurement ("click", outbound).
  });

  // ---- Scroll depth: 25 / 50 / 75 / 90 % (90 also sends the v2.2 event name) ----
  var hit = {};
  window.addEventListener('scroll', function () {
    var h = document.documentElement.scrollHeight - window.innerHeight;
    var pct = h <= 0 ? 100 : (window.scrollY / h) * 100;
    [25, 50, 75, 90].forEach(function (m) {
      if (pct >= m && !hit[m]) {
        hit[m] = 1;
        send('scroll_depth', { percent_scrolled: m });
        if (m === 90) send('scroll_depth_90', { page: PAGE });
      }
    });
  }, { passive: true });

  // ---- Time on page: milestones of time the tab was actually visible ----
  var shown = 0, last = Date.now(), done = {};
  setInterval(function () {
    var now = Date.now();
    if (document.visibilityState === 'visible') shown += (now - last) / 1000;
    last = now;
    [10, 30, 60, 120, 300].forEach(function (s) { if (shown >= s && !done[s]) { done[s] = 1; send('time_on_page', { seconds: s }); } });
  }, 2000);

  // ---- What people look at: each pick, area and gathering seen on screen (once each) ----
  if ('IntersectionObserver' in window) {
    var watch = function (sel, th, fn) {
      var els = document.querySelectorAll(sel);
      if (!els.length) return;
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (en) { if (en.isIntersecting) { fn(en.target); io.unobserve(en.target); } });
      }, { threshold: th });
      Array.prototype.forEach.call(els, function (x) { io.observe(x); });
    };
    watch('[data-ga="cafe_card_click"]', 0.6, function (el) {
      send('pick_view', { cafe_name: el.getAttribute('data-ga-cafe-name'), recommender: el.getAttribute('data-ga-recommender'),
                          area: el.getAttribute('data-ga-area'), link_location: sectionOf(el) });
    });
    watch('[data-area]', 0.15, function (el) { send('area_view', { area: el.getAttribute('data-area') }); });
    watch('[data-gathering]', 0.5, function (el) { send('gathering_view', { gathering: el.getAttribute('data-gathering') }); });
  }

  // ---- Community map loaded (Picks page) ----
  var map = document.querySelector('iframe[data-map]');
  if (map) map.addEventListener('load', function () { send('map_loaded', { event_category: 'Community Map', event_label: 'Cafe Hoppers Map' }); });

  // ---- Mobile menu ----
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('site-nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open)); nav.classList.toggle('open', !open);
      if (!open) send('menu_open', {});
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { btn.setAttribute('aria-expanded', 'false'); nav.classList.remove('open'); btn.focus(); }
    });
  }
})();
