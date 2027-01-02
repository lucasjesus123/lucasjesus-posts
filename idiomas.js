// Em studio.youtube.com/video/ID/translations. Antes: sessionStorage.ljD2=JSON.stringify({ID:{"Inglês":[titulo,descricao],...}}). Progresso em window.ljLog ("FIM" = acabou), uns 5 s por idioma.
// Espere a lista de idiomas aparecer na tela (até 20 s) antes de rodar. Se vier "sem item", recarregue a página e rode de novo.
window.ljLog=[];(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));const id=location.pathname.split('/')[2];const D=JSON.parse(sessionStorage.ljD2)[id];
const until=async(f,n=40)=>{for(let i=0;i<n;i++){const x=f();if(x)return x;await W(250)}return null};
const rows=()=>[...document.querySelectorAll('ytgn-video-translation-row')];const vis=e=>e.offsetParent;
for(const [l,[t,d]] of Object.entries(D)){try{
 let r=rows().find(x=>x.innerText.trim().split('\n')[0].trim()==l);
 if(!r){const b=[...document.querySelectorAll('button')].find(e=>/Adicionar idioma/.test(e.innerText)&&vis(e));b.click();
  const it=await until(()=>[...document.querySelectorAll('tp-yt-paper-item')].filter(vis).find(e=>e.innerText.trim()==l));if(!it){ljLog.push(l+': sem item');document.body.click();continue}
  it.click();r=await until(()=>rows().find(x=>x.innerText.trim().split('\n')[0].trim()==l));if(!r){ljLog.push(l+': sem linha');continue}}
 for(const e of [r,...r.querySelectorAll('*')])for(const n of ['mouseenter','mouseover'])e.dispatchEvent(new MouseEvent(n,{bubbles:n=='mouseover'}));
 const add=await until(()=>r.querySelector('#metadata-add'),12);if(!add){ljLog.push(l+': ja existe ou sem botao');continue}
 (add.querySelector('button')||add).click();
 const tas=await until(()=>{const a=[...document.querySelectorAll('ytgn-metadata-editor textarea, tp-yt-paper-dialog textarea, ytcp-dialog textarea')].filter(vis);return a.length>=4?a:null});
 if(!tas){ljLog.push(l+': sem campos');continue}await W(500);
 const fill=(e,v)=>{e.focus();e.select();document.execCommand('insertText',false,v)};fill(tas[1],t);fill(tas[3],d);await W(500);
 if(tas[1].value!=t||tas[3].value!=d){ljLog.push(l+': texto nao bate');break}
 const p=await until(()=>[...document.querySelectorAll('button')].filter(vis).find(e=>e.innerText.trim()=='Publicar'&&!e.disabled&&e.getAttribute('aria-disabled')!='true'));
 if(!p){ljLog.push(l+': sem publicar');break}p.click();
 const ok=await until(()=>![...document.querySelectorAll('textarea')].some(vis),60);await W(700);ljLog.push(l+(ok?': ok':': nao fechou'));if(!ok)break;
}catch(e){ljLog.push(l+': erro '+e.message);break}}ljLog.push('FIM')})();'rodando'
