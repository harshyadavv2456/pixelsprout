/* First tap or click into the game iframe, once per page view.
   Detects window blur when document.activeElement is the game iframe,
   then sends a GA4 event `game_frame_first_tap` with the game slug.
   Does not touch the game, the iframe, or any retention code. */
(function () {
  if (document.body && document.body.getAttribute('data-page') !== 'game') return;
  var sent = false;
  var ADS = /highperformanceformat|effectivecpmnetwork|googlesyndication|doubleclick|adservice|youtube|googletagmanager/i;
  var GAME = /gamepix|gamemonetize|scratch|itch\.io|crazygames|poki|gamedistribution|html5\.gamedistribution|play\.|\/embed/i;

  function isGameFrame(el) {
    if (!el || el.tagName !== 'IFRAME') return false;
    var src = el.getAttribute('src') || el.src || '';
    if (!src || ADS.test(src)) return false;
    if (el.closest && el.closest('.embed-frame-wrap, .stage')) return true;
    return GAME.test(src);
  }

  function slug() {
    var b = document.body;
    return (b && b.getAttribute('data-slug')) ||
      ((location.pathname.match(/\/games\/([^/]+?)\.html/) || [])[1] || '');
  }

  function send() {
    if (sent) return;
    sent = true;
    var payload = { game_slug: slug() };
    window.dataLayer = window.dataLayer || [];
    if (typeof window.gtag === 'function') {
      window.gtag('event', 'game_frame_first_tap', payload);
    } else {
      window.dataLayer.push(['event', 'game_frame_first_tap', payload]);
    }
  }

  function onBlur() {
    if (sent) return;
    if (isGameFrame(document.activeElement)) send();
  }

  window.addEventListener('blur', onBlur);
})();
