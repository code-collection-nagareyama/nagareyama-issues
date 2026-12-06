window.__chips=()=>[...document.querySelectorAll('button')].filter(b=>/^#/.test(b.innerText.trim())&&b.querySelector('svg')).map(b=>b.innerText.trim().slice(1));
window.__tag2=async function(t){const S=ms=>new Promise(r=>setTimeout(r,ms));if(__chips().includes(t))return 'has';const inp=document.querySelector('input[placeholder*="ハッシュタグ"]');if(!inp)return 'no input';inp.focus();Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(inp,t);inp.dispatchEvent(new Event('input',{bubbles:true}));await S(700);inp.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',keyCode:13,bubbles:true}));await S(900);return __chips().includes(t)?'added':'fail'};
window.__shFill=async function(sid,skipBody){const S=ms=>new Promise(r=>setTimeout(r,ms));
const all=await fetch('https://raw.githubusercontent.com/code-collection-nagareyama/nagareyama-issues/f5068d0b22fab688b88a91dcede43bf0519cf03f/assets/note-short/shorts.json').then(r=>r.json());const d=all[sid];window.__shD=d;
let pm;for(let i=0;i<30&&!(pm=document.querySelector('.ProseMirror'));i++)await S(500);if(!pm)return 'no editor';
const ta=document.querySelector('textarea');Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(ta,d.t);ta.dispatchEvent(new Event('input',{bubbles:true}));await S(500);
if(!skipBody){pm.focus();document.execCommand('selectAll');await S(300);const dt=new DataTransfer();dt.setData('text/html',d.h);dt.setData('text/plain',d.h.replace(/<[^>]+>/g,''));pm.dispatchEvent(new ClipboardEvent('paste',{clipboardData:dt,bubbles:true,cancelable:true}));await S(2000);}
[...document.querySelectorAll('*')].filter(e=>e.scrollHeight>e.clientHeight+50&&e.scrollTop>0).forEach(e=>e.scrollTop=0);window.scrollTo(0,0);await S(800);const c=d.cv;const blob=await fetch('https://raw.githubusercontent.com/code-collection-nagareyama/nagareyama-issues/844b8d1ce933da830ae8c98b5c9fa827fc820d8b/assets/note-covers/cover'+c+'.jpg').then(r=>r.blob());
let inp=null;const oc=HTMLInputElement.prototype.click;HTMLInputElement.prototype.click=function(){if(this.type==='file'){inp=this;return;}return oc.call(this)};
const hb=[...document.querySelectorAll('button')].find(b=>{const r=b.getBoundingClientRect();return !b.innerText.trim()&&!b.getAttribute('aria-label')&&r.top>40&&r.top<ta.getBoundingClientRect().top&&r.left>300});
if(!hb)return 'no header btn';hb.click();await S(600);
const up=[...document.querySelectorAll('button,[role=menuitem],li,div')].filter(e=>e.innerText&&e.innerText.trim().startsWith('画像をアップロード')).pop();if(!up)return 'no upload item';up.click();await S(400);if(!inp)return 'no input';
const d2=new DataTransfer();d2.items.add(new File([blob],'cover'+c+'.jpg',{type:'image/jpeg'}));inp.files=d2.files;inp.dispatchEvent(new Event('change',{bubbles:true}));
let sv;for(let i=0;i<30&&!sv;i++){await S(300);sv=[...document.querySelectorAll('button')].find(b=>b.innerText.trim()==='保存');}if(!sv)return 'no save';sv.click();
for(let i=0;i<40;i++){await S(500);const im=[...document.images].find(m=>m.getBoundingClientRect().top<document.querySelector('textarea').getBoundingClientRect().top&&m.getBoundingClientRect().width>300);if(im&&!/^blob:|^data:/.test(im.src)){HTMLInputElement.prototype.click=oc;await S(1500);return 'filled '+d.t.slice(0,20)+' | '+pm.innerText.length+' | cover '+c+' | '+location.pathname;}}
return 'timeout img';};
window.__shPrep=async function(sid,hm){const S=ms=>new Promise(r=>setTimeout(r,ms));const d=window.__shD;
[...document.querySelectorAll('button')].find(b=>/公開に進む/.test(b.innerText)).click();
let db;for(let i=0;i<30&&!(db=[...document.querySelectorAll('button')].find(b=>/日時の設定/.test(b.innerText)));i++)await S(500);if(!db)return 'no 日時の設定';
db.click();await S(1500);let dtb;for(let i=0;i<10&&!(dtb=[...document.querySelectorAll('button')].find(b=>/^2026年/.test(b.innerText.trim())));i++)await S(400);if(!dtb)return 'no date btn';
let dlg;for(let k=0;k<3&&!dlg;k++){dtb.click();await S(1000);dlg=document.querySelector('[role=dialog]');}if(!dlg)return 'no dlg';
const day=d.d;const cell=[...dlg.querySelectorAll('td button')].filter(e=>e.innerText.trim()===String(day)&&!e.disabled);if(!cell.length)return 'no day cell';cell[day<15?0:cell.length-1].click();await S(800);
const li=[...document.querySelector('[role=dialog]').querySelectorAll('li')].find(e=>e.innerText.trim()===hm);if(!li)return 'no time';li.scrollIntoView({block:'center'});li.click();await S(800);
document.body.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));await S(600);
let tr=[];for(const t of d.tags){tr.push(await window.__tag2(t));await S(300);}
const mg=await window.__mag2(['流山の議会とデータを、AIで調べる']);await S(500);
const now=[...document.querySelectorAll('button')].find(b=>/^2026年/.test(b.innerText.trim())).innerText;const want='2026年12月'+day+'日 '+hm;
const ch=__chips();const tags=ch.join(',')+(d.tags.every(t=>ch.includes(t))?'':' TAGMISS');
const mags=[...document.querySelectorAll('button')].filter(b=>/^追加/.test(b.innerText.trim())).map(b=>b.innerText.trim()).join(',');
return (now===want?'GO ':'STOP ')+now+' | '+tags+' | mag '+mg+' ['+mags+']';};
