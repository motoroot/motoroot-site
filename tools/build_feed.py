#!/usr/bin/env python3
"""Google Alışveriş (Merchant Center) ürün listesi ve ürün sayfaları.
Çalıştır: python3 tools/build_feed.py   (apply_update.py'den sonra, her gün)

Üretir:
  feed.xml            Merchant Center ürün feed'i (https://motoroot.com.tr/feed.xml)
  urun/<id>.html      her ürün için motoroot.com.tr üzerinde ürün sayfası (feed'deki link)
  i/<id>.jpg          ürün fotoğrafı (ph/*.json içindeki fotoğraflardan)
  sitemap-urun.xml    ürün sayfalarının site haritası

Sitede görünen ürünlerle aynı kurallar uygulanır: panelden (content/urunler.json) yapılan
ad/fiyat/tükendi/gizle düzenlemeleri, ve Shopier'de stokta olan ürünün sahibinden kopyasının gizlenmesi.
Feed'e sadece stokta olan ürünler girer. Tükenen veya kaldırılan ürünün sayfası da silinir.

Durum kuralı (Talat Bey'in kararı, 16 Ara 2026): Kask & Vizör ve Giyim kategorisi ikinci el,
diğer kategoriler sıfır. Başlığında "sıfır" geçen ürün her zaman sıfırdır."""
import json, re, os, glob, base64, html, unicodedata, datetime
from xml.sax.saxutils import escape as xesc
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://motoroot.com.tr'
WA = '905464368220'
USED_CATS = {'Kask & Vizör', 'Giyim'}

def j(path, default=None):
    try:
        return json.load(open(os.path.join(ROOT, path), encoding='utf-8'))
    except Exception:
        return default

def idof(x):
    m = re.search(r'(\d{6,})(?:/detay)?/?(?:[?#].*)?$', str(x or ''))
    return m.group(1) if m else ''

def dk(t):  # index.html'deki mükerrer anahtarıyla aynı
    t = str(t or '').replace('İ', 'i').replace('I', 'ı').lower()
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if not unicodedata.combining(c)).replace('ı', 'i')
    return re.sub(r'[^a-z0-9]+', ' ', re.sub(r'^motoroot\s+', '', t)).strip()

def visible_products():
    d = j('products.json', [])
    ov = (j('content/urunler.json', {}) or {}).get('duzenlemeler', []) or []
    O = {idof(o.get('link')): o for o in ov if isinstance(o, dict) and idof(o.get('link'))}
    out = []
    for p in d:
        p = dict(p)
        o = O.get(idof(p['u']))
        if o:
            if o.get('gizle'):
                continue
            if (o.get('baslik') or '').strip():
                p['t'] = o['baslik'].strip()
            if (o.get('fiyat') or 0) > 0:
                p['p'] = round(o['fiyat'])
            if o.get('tukendi') is True:
                p['so'] = 1
        out.append(p)
    sh = {dk(p['t']) for p in out if p['src'] == 'p' and not p.get('so')}
    return [p for p in out if not (p['src'] == 's' and dk(p['t']) in sh)]

def condition(p):
    if re.search(r'sıfır|sifir', p['t'], re.I):
        return 'new'
    return 'used' if p.get('c') in USED_CATS else 'new'

def gender(t):
    if re.search(r'kadın|kadin|lady|bayan|women', t, re.I): return 'female'
    if re.search(r'erkek|\bmen\b', t, re.I): return 'male'
    return 'unisex'

def write_if_changed(path, data, mode='w'):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or '.', exist_ok=True)
    if os.path.exists(full):
        old = open(full, 'rb' if 'b' in mode else 'r', **({} if 'b' in mode else {'encoding': 'utf-8'})).read()
        if old == data:
            return False
    with open(full, mode, **({} if 'b' in mode else {'encoding': 'utf-8'})) as f:
        f.write(data)
    return True

def tl(n):
    return f'{int(n):,}'.replace(',', '.') + ' TL'

def description(p, cond):
    parts = [p['t'] + '.']
    parts.append('Sıfır ürün.' if cond == 'new' else 'İkinci el ürün.')
    if p.get('b'): parts.append(f"Marka: {p['b']}.")
    if p.get('m'): parts.append(f"Uyumlu model: {p['m']}.")
    if p.get('z'): parts.append(f"Beden: {p['z']}.")
    parts.append('MotoRoot Antalya motosiklet ekipmanı mağazası. Türkiye\'nin her yerine kargo, mağazadan teslim ve montaj imkânı.')
    parts.append("Shopier'den kartla, sahibinden'den ya da WhatsApp üzerinden sipariş verebilirsiniz." if p['src'] == 'p'
                 else "sahibinden'den ya da WhatsApp üzerinden sipariş verebilirsiniz.")
    return ' '.join(parts)

PAGE = """<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | MotoRoot Antalya</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}"><link rel="icon" href="/favicon-32.png" type="image/png">
<meta property="og:type" content="product"><meta property="og:title" content="{title}"><meta property="og:image" content="{img}"><meta property="og:url" content="{url}">
<script type="application/ld+json">{ld}</script>
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-M2TDVML9"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
</script>
<script src="/tt.js" async></script>
<style>
:root{{color-scheme:light dark;--bg:light-dark(#f4f2ee,#121314);--card:light-dark(#fff,#1c1d1f);--ink:light-dark(#18191b,#ecebe8);--mute:light-dark(#62656b,#a3a6ab);--line:light-dark(#e2dfd8,#2c2e31)}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif}}
header{{background:#17181a;color:#fff;padding:12px 20px}}header a{{color:#fff;text-decoration:none;font-weight:700;letter-spacing:.02em}}
main{{max-width:980px;margin:24px auto;padding:0 16px;display:grid;gap:24px;grid-template-columns:repeat(auto-fit,minmax(280px,1fr))}}
.ph{{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}}.ph img{{width:100%;display:block;aspect-ratio:1;object-fit:contain}}
h1{{font-size:28px;line-height:1.15;margin:0 0 8px}}.price{{font-size:30px;font-weight:700;margin:8px 0}}
dl{{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;margin:16px 0;color:var(--mute)}}dt{{font-weight:600}}dd{{margin:0;color:var(--ink)}}
.btn{{display:block;text-align:center;padding:14px;border-radius:10px;font-weight:700;text-decoration:none;margin:10px 0}}
.shop{{background:#5b2bd6;color:#fff}}.sah{{background:#ffd100;color:#141414}}.wa{{background:#1fa855;color:#fff}}
.note{{color:var(--mute);font-size:14px}}footer{{max-width:980px;margin:24px auto 40px;padding:0 16px;color:var(--mute);font-size:14px}}
</style></head><body>
<header><a href="/">MotoRoot · Antalya</a></header>
<main><div class="ph"><img src="{img}" alt="{title}" width="420" height="420"></div>
<div><h1>{title}</h1><div class="price">{price}</div>
<dl><dt>Durum</dt><dd>{cond_tr}</dd>{extra}<dt>Stok</dt><dd>Stokta</dd></dl>
{buy}
<a class="btn wa" href="https://wa.me/{wa}?text={wa_text}">WhatsApp ile sipariş ver</a>
<p class="note">Havale/EFT ile ödeme veya mağazadan teslim için WhatsApp'tan yazın. Türkiye'nin her yerine kargo.</p>
<p><a href="/">← Tüm ürünler</a></p></div></main>
<footer>MotoRoot · Varlık Mah. Piri Reis Cad. No:26/A, 07050 Muratpaşa / Antalya · WhatsApp 0546 436 82 20 · Telefon 0242 237 82 20 · motoroot020@gmail.com</footer>
</body></html>
"""

def main():
    photos = {}
    for f in glob.glob(os.path.join(ROOT, 'ph', '*.json')):
        photos.update(json.load(open(f, encoding='utf-8')))
    prods = [p for p in visible_products() if not p.get('so')]
    keep_pages, keep_imgs, items, urls = set(), set(), [], []
    stats = {'urun': 0, 'yeni_sayfa': 0, 'fotografsiz': 0}
    for p in prods:
        pid = p['id']
        if pid in photos:
            img_rel = f'i/{pid}.jpg'
            write_if_changed(img_rel, base64.b64decode(photos[pid].split(',', 1)[1]), 'wb')
            keep_imgs.add(img_rel)
            img = f'{SITE}/{img_rel}'
        elif p.get('img'):
            img = p['img']
        else:
            stats['fotografsiz'] += 1
            continue
        cond = condition(p)
        url = f'{SITE}/urun/{pid}.html'
        desc = description(p, cond)
        extra = ''.join(f'<dt>{k}</dt><dd>{html.escape(str(v))}</dd>' for k, v in
                        (('Marka', p.get('b')), ('Uyumlu model', p.get('m')), ('Beden', p.get('z')), ('Kategori', p.get('c'))) if v)
        if p['src'] == 'p':
            buy = f'<a class="btn shop" href="{html.escape(p["u"])}" rel="nofollow">Shopier\'den kartla satın al</a>'
        else:
            buy = f'<a class="btn sah" href="{html.escape(p["u"])}" rel="nofollow">sahibinden\'den satın al</a>'
        wa_text = html.escape(quote(f'Merhaba, "{p["t"]}" ({tl(p["p"])}) ürünü hakkında bilgi almak istiyorum. {url}'))
        ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': p['t'], 'image': img, 'description': desc,
              'sku': pid, 'category': p.get('c', ''),
              'offers': {'@type': 'Offer', 'url': url, 'priceCurrency': 'TRY', 'price': str(int(p['p'])),
                         'availability': 'https://schema.org/InStock',
                         'itemCondition': 'https://schema.org/' + ('NewCondition' if cond == 'new' else 'UsedCondition'),
                         'seller': {'@type': 'Organization', 'name': 'MotoRoot'}}}
        if p.get('b'):
            ld['brand'] = {'@type': 'Brand', 'name': p['b']}
        page = PAGE.format(title=html.escape(p['t']), desc=html.escape(desc[:300]), url=url, img=html.escape(img),
                           ld=json.dumps(ld, ensure_ascii=False).replace('</', '<\\/'), price=tl(p['p']),
                           cond_tr='Sıfır' if cond == 'new' else 'İkinci el', extra=extra, buy=buy, wa=WA, wa_text=wa_text)
        rel = f'urun/{pid}.html'
        if not os.path.exists(os.path.join(ROOT, rel)):
            stats['yeni_sayfa'] += 1
        write_if_changed(rel, page)
        keep_pages.add(rel)
        urls.append(url)
        it = [('g:id', pid), ('title', p['t'][:150]), ('description', desc[:5000]), ('link', url), ('g:image_link', img),
              ('g:availability', 'in_stock'), ('g:price', f"{int(p['p'])}.00 TRY"), ('g:condition', cond),
              ('g:identifier_exists', 'no'), ('g:product_type', ' > '.join(x for x in (p.get('c'), p.get('y')) if x))]
        if p.get('b'): it.append(('g:brand', p['b']))
        if p.get('c') in ('Giyim', 'Kask & Vizör'):
            it += [('g:age_group', 'adult'), ('g:gender', gender(p['t']))]
            if p.get('z'): it.append(('g:size', p['z']))
        items.append('<item>' + ''.join(f'<{k}>{xesc(str(v))}</{k}>' for k, v in it if v) + '</item>')
        stats['urun'] += 1
    feed = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel>'
            f'<title>MotoRoot ürünleri</title><link>{SITE}/</link><description>MotoRoot Antalya motosiklet ekipmanı</description>\n'
            + '\n'.join(items) + '\n</channel></rss>\n')
    write_if_changed('feed.xml', feed)
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
          + ''.join(f'<url><loc>{u}</loc></url>' for u in urls) + '</urlset>\n')
    write_if_changed('sitemap-urun.xml', sm)
    removed = 0
    for f in glob.glob(os.path.join(ROOT, 'urun', '*.html')) + glob.glob(os.path.join(ROOT, 'i', '*.jpg')):
        rel = os.path.relpath(f, ROOT)
        if rel not in keep_pages and rel not in keep_imgs:
            os.remove(f); removed += f.endswith('.html')
    stats['silinen_sayfa'] = removed
    rb = os.path.join(ROOT, 'robots.txt'); r = open(rb).read()
    if 'sitemap-urun.xml' not in r:
        open(rb, 'w').write(r.rstrip('\n') + f'\nSitemap: {SITE}/sitemap-urun.xml\n')
    print(json.dumps(stats, ensure_ascii=False))

if __name__ == '__main__':
    main()
