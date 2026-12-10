(function () {
  'use strict';

  // Renseignez votre identifiant GoatCounter gratuit (ex: 'encheresautopro') pour activer
  // le suivi d'audience sans cookies ni bandeau RGPD. Vide = 0 requête externe.
  const GOATCOUNTER_SITE = '';

  function trackEvent(path, title) {
    if (!GOATCOUNTER_SITE) return;
    if (window.goatcounter && typeof window.goatcounter.count === 'function') {
      window.goatcounter.count({ path: path, title: title, event: true });
    }
  }

  function bindTracking() {
    document.querySelectorAll('[data-checkout]').forEach(function (el) {
      el.addEventListener('click', function () {
        var plan = el.getAttribute('data-checkout') || 'unknown';
        trackEvent('/cta-polar-' + plan, 'Clic checkout Polar (' + plan + ')');
      });
    });

    document.querySelectorAll('a[href]').forEach(function (link) {
      var href = link.getAttribute('href') || '';
      if (href.indexOf('addons.mozilla.org') !== -1) {
        link.addEventListener('click', function () {
          trackEvent('/store-firefox-amo', 'Clic lien Firefox AMO');
        });
      } else if (href.indexOf('chromewebstore.google.com') !== -1) {
        link.addEventListener('click', function () {
          trackEvent('/store-chrome-cws', 'Clic lien Chrome Web Store');
        });
      } else if (href.indexOf('microsoftedge.microsoft.com') !== -1) {
        link.addEventListener('click', function () {
          trackEvent('/store-edge-addons', 'Clic lien Edge Add-ons');
        });
      }
    });

    var calcPage = document.body && document.querySelector('[data-calc]');
    if (calcPage) {
      var calcType = calcPage.getAttribute('data-calc') || 'generic';
      var calcTracked = false;
      document.querySelectorAll('input, select').forEach(function (inp) {
        inp.addEventListener('change', function () {
          if (calcTracked) return;
          calcTracked = true;
          trackEvent('/calc-use-' + calcType, 'Utilisation calculateur ' + calcType);
        });
      });
    }
  }

  if (GOATCOUNTER_SITE) {
    var script = document.createElement('script');
    script.async = true;
    script.src = 'https://gc.zgo.at/count.js';
    script.setAttribute('data-goatcounter', 'https://' + GOATCOUNTER_SITE + '.goatcounter.com/count');
    document.head.appendChild(script);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', bindTracking);
  } else {
    bindTracking();
  }
})();
