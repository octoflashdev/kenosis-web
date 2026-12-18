/* Privacy-first website analytics: self-hosted Matomo, cookieless. */
(function () {
  var u = "https://core.octoflash.com/";
  var _paq = (window._paq = window._paq || []);
  _paq.push(["disableCookies"]);
  _paq.push(["setTrackerUrl", u + "matomo.php"]);
  _paq.push(["setSiteId", "1"]);
  _paq.push(["trackPageView"]);
  _paq.push(["enableLinkTracking"]);
  document.addEventListener(
    "click",
    function (ev) {
      var a = ev.target && ev.target.closest ? ev.target.closest('a[href*="play.google.com"]') : null;
      if (!a) return;
      window._paq.push(["trackEvent", "Google Play", "click", document.location.pathname]);
    },
    true
  );
  var d = document;
  var g = d.createElement("script");
  var s = d.getElementsByTagName("script")[0];
  g.async = true;
  g.src = u + "matomo.js";
  s.parentNode.insertBefore(g, s);
})();
