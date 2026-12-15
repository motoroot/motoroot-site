#!/usr/bin/env python3
"""Günlük güncelleme: python3 tools/apply_update.py guncelleme.json
guncelleme.json:
{
 "shopier": {"ids": "id1,id2,...", "nw": [{"id","t","p","i","so"}], "ch": [{"id","p","so"}]}  # tools/shopier_diff.js çıktısı (veya "all": tam liste)
 "sahibinden": {"live": ["ilanno",...], "nw": [{"id","t","p","i","h"}], "ch": [{"id","p"}]}  # tools/sahibinden_page.js sayfa sonuçları birleşik
}
Eksik bölüm verilirse o kaynağa dokunulmaz. Güvenlik: bir kaynakta ürünlerin %20'sinden fazlası
kayboluyorsa o kaynakta silme yapılmaz (eksik okuma şüphesi)."""
import json,sys,re,datetime,os
sys.path.insert(0,os.path.dirname(__file__))
from classify import classify
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U=json.load(open(sys.argv[1],encoding='utf-8'))
P=os.path.join(ROOT,'products.json');d=json.load(open(P,encoding='utf-8'))
log={'yeni':[],'silinen':[],'fiyat':[],'stok':[]}
def drop(ids,src,label):
    cur=[p for p in d if p['src']==src]
    if cur and len(ids)>0.2*len(cur):
        print(f'UYARI: {label} için {len(ids)} ürün kayıp görünüyor, silme atlandı'); return
    for p in list(d):
        if p['src']==src and p['id'][1:] in ids: d.remove(p); log['silinen'].append(p['t'])
if 'shopier' in U:
    SH=U['shopier']
    if 'all' in SH: allx={str(x['id']):x for x in SH['all'] if x.get('id')}
    else:  # kısa biçim: ids (virgüllü metin veya liste) + nw + ch
        ids=SH['ids'].split(',') if isinstance(SH['ids'],str) else SH['ids']
        cur={p['id'][1:]:p for p in d if p['src']=='p'}
        allx={str(k):{'id':str(k),'t':cur[str(k)]['t'] if str(k) in cur else '','p':cur[str(k)]['p'] if str(k) in cur else 0,'so':cur[str(k)].get('so',0) if str(k) in cur else 0} for k in ids if k}
        for x in SH.get('nw',[])+SH.get('ch',[]):
            k=str(x['id']);allx.setdefault(k,{'id':k});allx[k].update(x)
    have={p['id'][1:]:p for p in d if p['src']=='p'}
    for k,x in allx.items():
        if k in have:
            p=have[k]
            if x.get('p') and x['p']!=p['p']: log['fiyat'].append(f"{p['t']}: {p['p']} → {x['p']}"); p['p']=x['p']
            if int(x.get('so',0))!=int(p.get('so',0)): p['so']=int(x.get('so',0)); log['stok'].append(f"{p['t']}: {'tükendi' if p['so'] else 'stokta'}")
        else:
            p={'id':'p'+k,'src':'p','t':x['t'].strip(),'p':int(x.get('p') or 0),'u':'https://www.shopier.com/'+k,'so':int(x.get('so',0)),'g':-1,'img':x.get('i','')}
            classify(p); d.insert(0,p); log['yeni'].append('Shopier: '+p['t'])
    drop({k for k in have if k not in allx},'p','Shopier')
if 'sahibinden' in U:
    S=U['sahibinden'];live=set(map(str,S.get('live',[])))
    have={p['id'][1:]:p for p in d if p['src']=='s'}
    for x in S.get('nw',[]):
        k=str(x['id'])
        if k in have or '/photos/' not in x.get('i',''): continue
        t=re.sub(r'^MotoRoot\s+','',x['t'].strip())
        p={'id':'s'+k,'src':'s','t':t,'p':int(x.get('p') or 0),'u':'https://www.sahibinden.com'+x['h'],'so':0,'g':-1,'img':x['i'].replace('lthmb_','x5_')}
        classify(p,x.get('h')); d.insert(0,p); log['yeni'].append('sahibinden: '+p['t'])
    for x in S.get('ch',[]):
        p=have.get(str(x['id']))
        if p and x.get('p') and x['p']!=p['p']: log['fiyat'].append(f"{p['t']}: {p['p']} → {x['p']}"); p['p']=x['p']
    if live: drop({k for k in have if k not in live},'s','sahibinden')
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
# alt bilgideki tarih notu
ay=['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık']
now=datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=3)
I=os.path.join(ROOT,'index.html');s=open(I,encoding='utf-8').read()
s=re.sub(r'id="note">[^<]*',f'id="note">Ürün bilgileri ve fiyatlar {now.day} {ay[now.month-1]} {now.year} tarihinde Shopier ve sahibinden\'den güncellendi. Güncel fiyat ve stok için ürünün ilanına bakın.',s,count=1)
open(I,'w',encoding='utf-8').write(s)
sm=os.path.join(ROOT,'sitemap.xml');x=open(sm).read();open(sm,'w').write(re.sub(r'<lastmod>[^<]*</lastmod>',f'<lastmod>{now:%Y-%m-%d}</lastmod>',x))
print(json.dumps({k:len(v) for k,v in log.items()},ensure_ascii=False));print(json.dumps(log,ensure_ascii=False,indent=1))
