// shopier_collect.js bittikten sonra (window.__done===true) aynı sekmede çalıştırılır.
// Sitedeki listeyle karşılaştırır: tüm ürün numaraları + yeni ürünler + fiyat/stok değişenler.
(async()=>{
 const res=window.__res||[];
 const site=await fetch('https://motoroot.com.tr/products.json',{cache:'no-cache'}).then(r=>r.json());
 const have={};site.filter(p=>p.src==='p').forEach(p=>have[p.id.slice(1)]=p);
 return {n:res.length,ids:res.map(x=>x.id).join(','),nw:res.filter(x=>!have[x.id]),
  ch:res.filter(x=>have[x.id]&&(have[x.id].p!==x.p||have[x.id].so!==x.so)).map(x=>({id:x.id,p:x.p,so:x.so}))};
})()
