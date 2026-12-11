/* Café Hoppers v3 · analytics + small interactions. No inline scripts (CSP-friendly).
   GA4 event names are unchanged from v2.2 so reporting continues (see docs/adr/ADR-006). */
(function () {
  var GA = document.documentElement.getAttribute('data-ga4');
  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  window.gtag = gtag;
  // Only the live domain reports to GA4, so previews and local tests don't pollute the data.
  var LIVE = /(^|\.)nodebasehub\.com$/.test(location.hostname);
  if (GA && LIVE) { gtag('js', new Date()); gtag('config', GA); }
  function send(name, params) { try { gtag('event', name, params || {}); } catch (e) {} }

  document.addEventListener('click', function (e) {
    var el = e.target.closest('[data-ga]');
    if (!el) return;
    var p = {};
    Array.prototype.forEach.call(el.attributes, function (a) {
      if (a.name.indexOf('data-ga-') === 0) p[a.name.slice(8).replace(/-/g, '_')] = a.value;
    });
    send(el.getAttribute('data-ga'), p);
  });

  // 90% scroll depth, once per page (event name kept from v2.2)
  var page = document.body.getAttribute('data-page') || 'page', done = false;
  window.addEventListener('scroll', function () {
    if (done) return;
    if ((window.scrollY + window.innerHeight) / document.body.scrollHeight >= 0.9) { done = true; send('scroll_depth_90', { page: page }); }
  }, { passive: true });

  // Community map loaded (Picks page)
  var map = document.querySelector('iframe[data-map]');
  if (map) map.addEventListener('load', function () { send('map_loaded', { event_category: 'Community Map', event_label: 'Cafe Hoppers Map' }); });

  // Gathering seen on screen (Gatherings page), once each. Additive event (ADR-006).
  var gs = document.querySelectorAll('[data-gathering]');
  if (gs.length && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (en.isIntersecting) { send('gathering_view', { gathering: en.target.getAttribute('data-gathering') }); io.unobserve(en.target); }
      });
    }, { threshold: 0.5 });
    Array.prototype.forEach.call(gs, function (g) { io.observe(g); });
  }

  // Mobile menu
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('site-nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open)); nav.classList.toggle('open', !open);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { btn.setAttribute('aria-expanded', 'false'); nav.classList.remove('open'); btn.focus(); }
    });
  }
})();
