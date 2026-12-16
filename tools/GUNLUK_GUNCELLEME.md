# MotoRoot günlük ürün güncellemesi

Amaç: Shopier mağazası ve sahibinden ilanlarındaki yeni ürünleri, fiyat ve stok değişikliklerini
https://motoroot.com.tr sitesine (bu depo, GitHub Pages) yansıtmak.

Bu sitelere sunucudan erişilemez; okuma Talat Bey'in Chrome'unda (Claude in Chrome) yapılır.
Shopier'in iç servisine (search_product API) CSRF anahtarıyla istek atmak YASAK; sadece sayfayı kaydırıp ekrandaki kartları oku.
Hiçbir yerde satın alma, ilan düzenleme, mesaj gönderme yapılmaz. Sadece okuma.

## Adımlar

1. Depoyu hazırla: `git clone https://github.com/motoroot/motoroot-site` (veya mevcutsa `git pull`).
   Push için `git -c push.negotiate=true push` kullan.

2. **Shopier** (Chrome'da yeni sekme):
   - `https://www.shopier.com/MotoRoot` aç, 5 sn bekle.
   - `tools/shopier_collect.js` içeriğini sayfada çalıştır ("started" döner). Sayfa kendi kendine kayar.
   - 30 sn aralıklarla `({d:window.__done,n:document.querySelectorAll('.product-card').length})` ile kontrol et.
     `__done` true olana kadar bekle (genelde 2–4 dakika).
     Kart sayısı takılırsa (ör. 300–500'de durursa) kaydırmaya devam et:
     son kartı `scrollIntoView` yap, `scrollBy(0,600)` / `scrollBy(0,-300)` ile oynat, sayı artmayı bırakınca dur,
     sonra `shopier_collect.js`'i yeniden çalıştır (yüklenmiş kartları okur).
   - Sonra `tools/shopier_diff.js` çalıştır. Çıktıyı (n, ids, nw, ch) al.
   - Kontrol: `n` bir önceki Shopier ürün sayısının (products.json'daki src=p) %90'ından azsa okuma eksiktir,
     Shopier bölümünü bu gün güncellemeye KOYMA.

3. **sahibinden**: her sayfa için (pagingOffset = 0, 50, 100, … toplam ilan sayısına kadar):
   - `https://www.sahibinden.com/arama?userId=aXYoNxjYuUd0ksqsPAI4Hlg&pagingSize=50&pagingOffset=N` aç, 4 sn bekle.
   - `tools/sahibinden_page.js` içeriğini çalıştır. Çıktıdaki `ids`, `nw`, `ch` değerlerini biriktir.
     Sayfadaki `total` metninden ("Aramanızda 294 ilan bulundu.") kaç sayfa olduğunu hesapla.
   - Fotoğrafı olmayan / MotoRoot'a ait olmayan reklam satırlarını (i alanında `/photos/` yoksa) at.
   - Bir güvenlik doğrulaması (robot kontrolü) çıkarsa çözmeye çalışma; sahibinden bölümünü bu gün atla.
   - Kontrol: toplanan ilan sayısı `total`'dan çok azsa sahibinden bölümünü koyma.

4. `guncelleme.json` dosyasını yaz:
   ```json
   {"shopier": {"ids": "…", "nw": […], "ch": […]},
    "sahibinden": {"live": ["ilanno", …], "nw": […], "ch": […]}}
   ```
   (Atlanan kaynağı hiç yazma.) Sonra: `python3 tools/apply_update.py guncelleme.json`
   Program yeni ürünleri kategorize eder (tools/classify.py), satılan/kaldırılan ilanları çıkarır,
   fiyat ve stokları günceller, alt bilgideki tarihi ve sitemap'i yeniler.
   %20'den fazla ürün kaybolmuş görünüyorsa silmeyi kendisi atlar.

4b. `python3 tools/dedupe_report.py` çalıştır. Aynı ürün hem Shopier'de (stokta) hem sahibinden'de
   varsa site sahibinden ilanını otomatik gizler (index.html içindeki kural), Shopier ilanı kalır.
   Aynı platformdaki aynı adlı ilanlara (ör. farklı desenli "Tank Pad"ler) dokunulmaz. Bu rapor sadece
   kaç ilanın gizlendiğini söyler; products.json'dan silme yapma.

4c. `python3 tools/build_feed.py` çalıştır. Google Alışveriş feed'ini (feed.xml), ürün sayfalarını (urun/),
   ürün fotoğraflarını (i/) ve sitemap-urun.xml'i yeniler; tükenen/kaldırılan ürünlerin sayfalarını siler.
   Çıktıdaki "urun" sayısını özete yaz. Merchant Center feed'i her gün https://motoroot.com.tr/feed.xml adresinden çeker.

5. Değişiklik varsa: `git add -A products.json index.html sitemap.xml feed.xml sitemap-urun.xml robots.txt urun i && git commit -m "Günlük güncelleme: …" && git push`.
   Değişiklik yoksa commit yapma.

6. 1–2 dk sonra `https://motoroot.com.tr/?v=<tarih>` aç, ürün sayısının (üstteki 1015 ürün gibi) beklendiği gibi
   olduğunu ve yeni ürünlerin fotoğraflarının yüklendiğini kontrol et.

7. Talat Bey'e Türkçe kısa özet yaz: kaç yeni ürün (adlarıyla), kaç ürün kaldırıldı, fiyat/stok değişiklikleri,
   atlanan kaynak varsa nedeni, Shopier'de de olduğu için gizlenen sahibinden ilanı sayısı (yeni gizlenenleri adlarıyla). Değişiklik yoksa "Bugün yeni ürün yok" de.

## Notlar
- Yeni ürün fotoğrafları doğrudan Shopier/sahibinden adresinden gösterilir (products.json'da `img` alanı, `g:-1`).
- Panelden (Pages CMS, content/urunler.json) yapılan ürün düzenlemeleri bu güncellemeden etkilenmez.
- Ürün adı ve fiyatı her zaman kaynaktan gelir; site üzerinde değiştirilmek istenirse panel kullanılır.
