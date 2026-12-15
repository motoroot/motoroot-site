# MotoRoot ürün sınıflandırma kuralları (kategori c, tür y, marka b, beden z, motor modeli m)
import re
def cat(title,hint):
    t=title.lower()
    if re.search(r'vizör|vizor',t): return 'Kask & Vizör'
    if re.search(r'\bkask\b|helmet',t) and 'askı' not in t: return 'Kask & Vizör'
    if re.search(r'\bmont\b|pantolon|tulum|\bbot\b|eldiven|yelek|ceket|\bjean|\bkot\b|sweatshirt',t): return 'Giyim'
    if re.search(r'\bayna',t) and 'aynalı manet' not in t: return 'Ayna'
    if re.search(r'shoei|agv|ls2|airframe|interkom|intercom',t): return 'Kask & Vizör'
    if re.search(r'koruma|armor|sırt|dizlik|crash|slider|kafes|koruyucu|tampon|bellik',t): return 'Koruma'
    if re.search(r'header|araboru|ara boru|kat iptal|valf|link pipe|db killer|susturucu',t): return 'Headers & Valf'
    if re.search(r'egzoz|akrapov|sc project|yoshimura|gpr|g\.p\.r|austin|mivv|leo ?vince|arrow|termignoni|\bm4\b|karbon uç|titanium',t): return 'Egzoz'
    if re.search(r'ayna',t): return 'Ayna'
    h=(hint or '').lower()
    if h in ('akrapoviç','sc project','yoshimura','gpr','austin racing','mivv','m4','kuyruk altı egzozlar'): return 'Egzoz'
    if h in ('headers araboru','valf'): return 'Headers & Valf'
    if h=='ayna': return 'Ayna'
    if h=='kask': return 'Kask & Vizör'
    if h=='mont': return 'Giyim'
    if 'egzoz' in h or 'yedek-parca' in h: return 'Egzoz'
    if 'kask-kiyafet' in h: return 'Giyim'
    return 'Aksesuar'
def n(s): return s.replace('İ','i').lower().replace('İ','i').replace('ı','i').replace('ş','s').replace('ğ','g').replace('ü','u').replace('ö','o').replace('ç','c').replace('â','a')
TYPES=[('Vizör',r'vizor'),('Kask',r'\bkask\b(?! aski)'),('Mont',r'\bmont\b|ceket|yelek|gomlek'),('Pantolon',r'pantolon|\bjean'),('Tulum',r'tulum'),('Bot & Ayakkabı',r'\bbot\b|ayakkabi'),('Eldiven',r'eldiven'),
 ('Vücut Koruma',r'body armor|sirt koruma|dizlik|bellik|korumali tisort'),('Blok Koruma',r'blok koruma|motor koruma|crash|slider|takoz'),('Manet & Koruma',r'manet'),
 ('Ayna',r'\bayna(?!li manet)'),('Telefon Tutucu',r'telefon tutucu'),('İnterkom',r'interkom|intercom|bluetooth kulaklik'),('Winglet',r'winglet|kanat (kirmizi|mavi|mat)|sr kanat'),('Headers / Araboru',r'header|araboru|ara boru|kat iptal|link pipe'),('Valf',r'valf'),('Egzoz Ucu',r'\buc\b|\bucu\b|egzoz karbon kapak|izgara'),('Egzoz',r'egzoz|akrapov|sc project|yoshimura|gpr|austin|mivv|leo ?vince|arrow|termignoni|\bm4\b|susturucu|tup'),
 ('Ayna',r'ayna'),('Depo Tutamaç',r'depo tutamac'),('Tank Pad',r'tank pad'),('Basamak',r'basamak'),('Gidon & Elcik',r'gidon|elcik'),('Plakalık',r'plakalik'),('Çamurluk',r'camurluk'),('Kol Çorabı',r'kol corab')]
BR=['Akrapoviç','SC Project','Yoshimura','GPR','Austin Racing','Mivv','Arrow','Leo Vince','Termignoni','Two Brothers','M4','Tridente','Dainese','Alpinestars','Revit','Held','Spidi','Shoei','AGV','LS2','MT Helmets','Givi','Icon','Hein Gericke','Clover','FLM','Macna','Vanucci','Bullet Proof','Riderdenim','Damen','Suomy','IXS','Polo','Hudson','Sanmaru','Draggin','Motobike Jeans','John Doe','Forte GT','Nebel','R-Max','Rusty Stitches','Desi','Falco','Powertector','Sas-Tec','ATWYLD','Protaper','M-Tech','Fox','Rukka','Richa','Furygan','Klim','Ixon','Oxford','Scorpion','HJC','Nolan','Caberg','Bell','Arai','Kabuto','X-Lite','Shark','Airoh','Pro-Biker','Evotech','Moto Root']
BRK={b:re.compile(r'(?<![a-z])'+re.escape(n(b)).replace('\\ ','[ -]?')+r'(?![a-z])') for b in BR}
ALIAS={'g.p.r':'GPR','mtech':'M-Tech','m tech':'M-Tech','ixs':'IXS','sc-project':'SC Project','leovince':'Leo Vince','motoroot':None}
MOTOB=['Yamaha','Honda','Kawasaki','BMW','KTM','Ducati','Suzuki','CF Moto','Triumph','Aprilia','Benelli','Harley','Vespa','Kymco','Sym','Bajaj','Mondial']
MODELS=[('BMW','S1000RR',r's ?1000'),('Yamaha','MT-07',r'mt ?-?07|xsr ?700|tenere ?700|tracer ?700'),('Yamaha','MT-09',r'mt ?-?09|xsr ?900|tracer ?900'),('Yamaha','MT-25 / R25 / R3',r'mt ?-?25|\br ?25\b|\br3\b|mt ?-?03'),('Yamaha','XJ6',r'xj ?6'),('Yamaha','R6',r'\br ?6\b'),('Yamaha','R1',r'\br ?1\b'),('Yamaha','XMAX',r'x ?max'),('Yamaha','TMAX',r't ?max'),('Yamaha','NMAX',r'n ?max'),
 ('Honda','PCX',r'pcx'),('Honda','Forza',r'forza'),('Honda','ADV / X-ADV',r'\badv\b|x-?adv'),('Honda','NC700/750',r'nc ?7[05]0'),('Honda','CB/CBR650',r'cbr? ?650'),('Honda','CBR1000RR',r'cbr ?1000'),('Honda','CB125R / CB250R',r'cb ?125|cb ?250'),
 ('Kawasaki','Z900',r'z ?900'),('Kawasaki','Z650 / Ninja 650',r'z ?650|ninja ?650'),('Kawasaki','ZX-4R / ZX-25R',r'zx ?-?4|zx ?-?25'),('Kawasaki','Ninja 400 / Z400',r'ninja ?400|z ?400|ninja ?250'),('Kawasaki','ZX-6R / ZX-10R',r'zx ?-?6r?|zx ?-?10'),
 ('BMW','R1200/1250 GS',r'r ?12[05]0|\bgs\b'),('KTM','Duke 125/250/390',r'duke|\brc ?390|\b390\b'),('KTM','Duke 790/890',r'790|890'),
 ('Ducati','Monster',r'monster'),('Ducati','Scrambler',r'scrambler'),('Ducati','Panigale',r'panigale|v ?4|959|899'),('Suzuki','GSX-8S / GSX-S',r'gsx'),('Suzuki','Burgman',r'burgman'),('CF Moto','NK / SR',r'nk ?250|nk ?450|450 ?sr|250 ?sr|\bnk\b|\bsr\b'),('Benelli','TRK / Leoncino',r'trk|leoncino'),('Vespa','',r'vespa')]
SIZES=['XS','S','M','L','XL','XXL','3XL','4XL','5XL']
def size(t):
    s=t.upper().replace('2XL','XXL')
    m=re.search(r'(\d{2})\s*NUMARA',s)
    if m: return m.group(1)+' numara'
    m=re.search(r'(?:/|\b)(?:\d{2}-)?(XS|XXL|3XL|4XL|5XL|XL|S|M|L)\b(?:\s*BEDEN)?',s)
    if m and ('BEDEN' in s or '/' in s): return m.group(1)
    m=re.search(r'/\s*(\d{2}-\d{2})\s*BEDEN',s)
    if m: return m.group(1)
    m=re.search(r'/\s*(\d{2})(?:-\w+)?\s*BEDEN',s)
    if m: return m.group(1)
    return ''

EXTRA=[('Kapak',r'mono kapak|karbon kapak(?!.*egzoz)|kontak grenaj'),('Ön Cam',r'spor cam|on cam|winds'),('Sweatshirt',r'sweatshirt|hoodie'),('Takip Cihazı',r'takip cihazi'),('Plakalık',r'plakalik')]
def classify(p,hint=None):
    """p: {'t':başlık,...} — c,y,b,z,m alanlarını doldurur."""
    if not p.get('c'): p['c']=cat(p['t'],hint)
    t=p['t']; nt=n(t)
    t=p['t']; nt=n(t)
    p['y']=next((k for k,r in TYPES if re.search(r,nt)),'Diğer')
    if p['c']=='Giyim' and p['y']=='Diğer': p['y']='Mont' if 'mont' in nt else p['y']
    b=''
    for k,v in ALIAS.items():
        if k in nt and v: b=v
    if not b: b=next((x for x in BR if BRK[x].search(nt)),'')
    if b=='Moto Root': b=''
    garment=p['c'] in ('Giyim','Kask & Vizör') or p['y'] in ('Vücut Koruma',)
    if garment and not b and re.search(r'\bktm\b',nt): b='KTM'
    if garment and not b and re.search(r'markasiz',nt): b='Markasız'
    p['b']=b
    p['z']=size(t) if (garment or p['c'] in ('Koruma',)) else ''
    mo=''
    if not garment:
        for mb,mm,r in MODELS:
            if re.search(r,nt) and (mb.lower().split()[0] in nt or mm.lower() in nt or True):
                mo=mb+' '+mm; break
        if not mo:
            mb=next((x for x in MOTOB if re.search(r'(?<![a-z])'+n(x)+r'(?![a-z])',nt)),'')
            if mb: mo=mb
    p['m']=mo
    
    if p['y'] in ('Diğer','Egzoz Ucu'):
        for k,r in EXTRA:
            if re.search(r,nt): p['y']=k; break
    if p['y']=='Ayna': p['c']='Ayna'
    if p['y'] in ('Telefon Tutucu','Winglet','Takip Cihazı','Kapak','Ön Cam','Plakalık') and p['c'] in ('Egzoz','Headers & Valf','Kask & Vizör','Giyim'): p['c']='Aksesuar'
    if p['y']=='Mont': p['c']='Giyim'
    if re.search(r'susturucu',nt) and p['c']=='Headers & Valf' and (re.search(r'egzoz|akrapov|yoshimura|sc project|zard|brocks|arrow|termignoni|leo ?vince|mivv|austin|gpr',nt)): p['c']='Egzoz'; p['y']='Egzoz'
    return p
