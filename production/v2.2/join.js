/* /join: ad landing hop. Records the WhatsApp join (with the ad's UTM codes) in GA4, then opens the group.
   Used by ads: https://nodebasehub.com/join?utm_source=facebook&utm_medium=social&utm_campaign=...&utm_content=<ad code>
   Add ?debug=1 to stop the automatic redirect while testing. */
(function () {
  var GA = document.documentElement.getAttribute('data-ga4');
  var WA = document.documentElement.getAttribute('data-wa');
  var q = new URLSearchParams(location.search);
  var LIVE = /(^|\.)nodebasehub\.com$/.test(location.hostname);
  var DEBUG = q.get('debug') === '1';
  // Owner opt-out: open any page with ?notrack=1 once on a device to stop it being counted (?notrack=0 undoes it).
  var NOTRACK = false;
  try {
    var nt = new URLSearchParams(location.search).get('notrack');
    if (nt === '1') localStorage.setItem('ch_notrack', '1');
    if (nt === '0') localStorage.removeItem('ch_notrack');
    NOTRACK = localStorage.getItem('ch_notrack') === '1';
  } catch (e) {}
  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  var gone = false;
  function go() { if (gone || DEBUG) return; gone = true; location.replace(WA); }
  var p = { location: 'join_page', page_type: 'join',
            ad_code: q.get('utm_content') || '(none)', utm_campaign: q.get('utm_campaign') || '(none)',
            utm_source: q.get('utm_source') || '(direct)', event_callback: go, event_timeout: 1500 };
  if (GA && LIVE && !NOTRACK) {
    gtag('js', new Date());
    gtag('config', GA, { content_group: 'Join', page_type: 'join' });
    gtag('event', 'whatsapp_join_click', p);
  }
  if (DEBUG) console.log('[ga] whatsapp_join_click', JSON.stringify(p));
  setTimeout(go, LIVE ? 1800 : 300);
})();
