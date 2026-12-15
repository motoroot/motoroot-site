// sahibinden mağaza arama sayfasında (userId=aXYoNxjYuUd0ksqsPAI4Hlg&pagingSize=50&pagingOffset=N) çalıştırılır.
// Sitede olmayan ilanların bilgisini ve sayfadaki tüm ilan numaralarını döndürür.
(async()=>{
 const site=await fetch('https://motoroot.com.tr/products.json',{cache:'no-cache'}).then(r=>r.json());
 const have={};site.filter(p=>p.src==='s').forEach(p=>have[p.id.slice(1)]=p);
 const rows=[...document.querySelectorAll('tr.searchResultsItem[data-id]')];
 const all=rows.map(r=>{const a=r.querySelector('a.classifiedTitle');const pt=(r.querySelector('.searchResultsPriceValue')||{}).innerText||'';
  return{id:r.dataset.id,t:(a?a.innerText:'').trim(),p:+(pt.split(',')[0].replace(/[^\d]/g,''))||0,i:(r.querySelector('img')||{}).src||'',h:a?a.getAttribute('href'):''}});
 return {total:(document.querySelector('.result-text')||{}).innerText||'',ids:all.map(x=>x.id),nw:all.filter(x=>!have[x.id]),ch:all.filter(x=>have[x.id]&&have[x.id].p!==x.p).map(x=>({id:x.id,p:x.p,op:have[x.id].p}))};
})()
