#!/usr/bin/env python3
"""Mükerrer ilan raporu: python3 tools/dedupe_report.py
Kural (index.html ile aynı): aynı ürün adı hem Shopier'de (stokta) hem sahibinden'de varsa
sitede sahibinden ilanı gizlenir, Shopier ilanı kalır. Aynı platformdaki aynı adlı ilanlara dokunulmaz.
Panelden (content/urunler.json) gizlenen veya tükendi yapılan Shopier ürünleri dikkate alınmaz."""
import json,re,os,unicodedata
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d=json.load(open(os.path.join(ROOT,'products.json'),encoding='utf-8'))
try: ov=json.load(open(os.path.join(ROOT,'content','urunler.json'),encoding='utf-8')).get('duzenlemeler',[])
except Exception: ov=[]
def idof(x):
    m=re.search(r'(\d{6,})(?:/detay)?/?(?:[?#].*)?$',str(x or ''));return m.group(1) if m else ''
O={idof(o.get('link')):o for o in ov if idof(o.get('link'))}
def dk(t):
    t=str(t or '').replace('İ','i').replace('I','ı').lower()
    t=unicodedata.normalize('NFD',t);t=''.join(c for c in t if not unicodedata.combining(c)).replace('ı','i')
    return re.sub(r'[^a-z0-9]+',' ',re.sub(r'^motoroot\s+','',t)).strip()
vis=[]
for p in d:
    o=O.get(idof(p['u']),{})
    if o.get('gizle'): continue
    so=1 if o.get('tukendi') is True else p.get('so',0)
    vis.append((p,so,(o.get('baslik') or '').strip() or p['t']))
sh={dk(t) for p,so,t in vis if p['src']=='p' and not so}
hid=[(p,t) for p,so,t in vis if p['src']=='s' and dk(t) in sh]
print(json.dumps({'gizlenen_sahibinden':len(hid),'liste':[f"{t} ({p['p']} TL, ilan {p['id'][1:]})" for p,t in hid]},ensure_ascii=False,indent=1))
