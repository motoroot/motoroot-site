/* MotoRoot ölçüm kodu: Google Analytics + TikTok pikseli + sipariş düğmesi tıklamaları.
   Tüm sayfalarda <head> içinde yüklenir: <script src="/tt.js" async></script>
   Etkinlikler:
     PageView / page_view        her sayfa açılışı
     ViewContent / view_item     ürün sayfası (/urun/...) açılışı, ürün kimliği ve fiyatıyla
     ClickButton / siparis_tiklama  Shopier veya sahibinden'e giden tıklama (kanal: shopier | sahibinden)
     Contact / iletisim_tiklama     WhatsApp veya telefon tıklaması */
(function (w, d) {
  var TIKTOK_PIXEL = 'DCH9UURC77U3TBBAN97G';
  var GA_ID = 'G-4KZ2D5QYG8';

  // Google Analytics (gtag.js)
  w.dataLayer = w.dataLayer || [];
  w.gtag = w.gtag || function () { w.dataLayer.push(arguments); };
  w.gtag('js', new Date());
  w.gtag('config', GA_ID);
  (function () {
    var s = d.createElement('script'); s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    var f = d.getElementsByTagName('script')[0]; f.parentNode.insertBefore(s, f);
  })();

  // TikTok'un resmi temel kodu
  !function (w, d, t) {
    w.TiktokAnalyticsObject = t; var ttq = w[t] = w[t] || [];
    ttq.methods = ["page", "track", "identify", "instances", "debug", "on", "off", "once", "ready", "alias", "group", "enableCookie", "disableCookie", "holdConsent", "revokeConsent", "grantConsent"];
    ttq.setAndDefer = function (t, e) { t[e] = function () { t.push([e].concat(Array.prototype.slice.call(arguments, 0))) } };
    for (var i = 0; i < ttq.methods.length; i++) ttq.setAndDefer(ttq, ttq.methods[i]);
    ttq.instance = function (t) { for (var e = ttq._i[t] || [], n = 0; n < ttq.methods.length; n++) ttq.setAndDefer(e, ttq.methods[n]); return e };
    ttq.load = function (e, n) {
      var r = "https://analytics.tiktok.com/i18n/pixel/events.js", o = n && n.partner;
      ttq._i = ttq._i || {}, ttq._i[e] = [], ttq._i[e]._u = r, ttq._t = ttq._t || {}, ttq._t[e] = +new Date, ttq._o = ttq._o || {}, ttq._o[e] = n || {};
      n = d.createElement("script"); n.type = "text/javascript", n.async = !0, n.src = r + "?sdkid=" + e + "&lib=" + t;
      e = d.getElementsByTagName("script")[0]; e.parentNode.insertBefore(n, e)
    };
    ttq.load(TIKTOK_PIXEL);
    ttq.page();
  }(w, d, 'ttq');

  function track(ev, props) { try { w.ttq.track(ev, props || {}); } catch (e) {} }
  function ga(ev, props) { try { w.gtag('event', ev, props || {}); } catch (e) {} }

  // Ürün sayfası: sayfadaki schema.org Product bilgisinden ürünü oku
  function product() {
    try {
      var s = d.querySelector('script[type="application/ld+json"]');
      var p = s && JSON.parse(s.textContent);
      if (!p || p['@type'] !== 'Product') return null;
      return { content_id: p.sku, content_type: 'product', content_name: p.name,
               value: Number(p.offers && p.offers.price) || 0, currency: 'TRY' };
    } catch (e) { return null; }
  }
  function gaItem(p) { return p && p.content_id ? { items: [{ item_id: p.content_id, item_name: p.content_name, price: p.value }], value: p.value, currency: 'TRY' } : {}; }
  function onReady() {
    var p = product();
    if (p) {
      track('ViewContent', { contents: [p], value: p.value, currency: 'TRY' });
      ga('view_item', gaItem(p));
    }
  }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', onReady); else onReady();

  // Sipariş düğmeleri: sitedeki tüm bağlantı tıklamalarını dinle
  d.addEventListener('click', function (e) {
    var a = e.target && e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var h = a.href || '', p = product() || {};
    var base = p.content_id ? { contents: [p], value: p.value, currency: 'TRY' } : {};
    var kanal = /shopier\.com/i.test(h) ? 'shopier' : /sahibinden\.com/i.test(h) ? 'sahibinden'
              : /^tel:/i.test(h) ? 'telefon' : /wa\.me|whatsapp\.com/i.test(h) ? 'whatsapp' : '';
    if (!kanal) return;
    if (kanal === 'shopier' || kanal === 'sahibinden') {
      track('ClickButton', Object.assign({ description: kanal }, base));
      ga('siparis_tiklama', Object.assign({ kanal: kanal }, gaItem(p)));
    } else {
      track('Contact', Object.assign({ description: kanal }, base));
      ga('iletisim_tiklama', Object.assign({ kanal: kanal }, gaItem(p)));
    }
  }, true);
})(window, document);
