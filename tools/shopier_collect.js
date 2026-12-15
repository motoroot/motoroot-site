// https://www.shopier.com/MotoRoot sayfasında çalıştırılır. Sonuç window.__res içine yazılır, bitince window.__done=true olur.
window.__done=false;window.__res=null;
(async()=>{
 const cnt=()=>document.querySelectorAll('.product-card').length;
 let last=-1,same=0;
 for(let i=0;i<150&&same<6;i++){window.scrollTo(0,document.body.scrollHeight);await new Promise(r=>setTimeout(r,1300));const n=cnt();if(n===last)same++;else{same=0;last=n}}
 const out=[...document.querySelectorAll('.product-card')].map(c=>{
  const a=c.querySelector('a[href*="/MotoRoot/"]');const id=(a&&a.href.match(/(\d{6,})/)||[])[1];
  const im=c.querySelector('img');const txt=c.innerText;const pm=txt.match(/([\d.]+)\s*\n?\s*TL/);
  const t=((c.querySelector('[class*=title],[class*=name]')||{}).innerText||txt.split('\n').filter(x=>x&&!/^(Yeni|Tükendi|İndirim|%)/.test(x))[0]||'').trim();
  return{id,t,p:pm?+pm[1].replace(/\./g,''):0,i:im?(im.getAttribute('data-src')||im.src||''):'',so:/tükendi|stokta yok|satıldı/i.test(txt)?1:0}
 }).filter(x=>x.id);
 const seen={};window.__res=out.filter(x=>seen[x.id]?0:(seen[x.id]=1));window.__done=true;
})();
'started';
