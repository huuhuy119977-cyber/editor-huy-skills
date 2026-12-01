(function(){
const O='#ff4a1c',B='#2a3cff',R='#e0202a',K='#0d0d0d',G='#1fa855',Y='#ffb400';
const stage=document.getElementById('stage');
const tl=gsap.timeline({paused:true});window.__timelines=window.__timelines||{};window.__timelines['main']=tl;
gsap.defaults({force3D:false});
window.__sfx=[];const sfx=(n,t,v=1)=>window.__sfx.push({n,t:+(+t).toFixed(3),v});
let seed=7;const rnd=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const $=(p,cls,css,html)=>{const d=document.createElement('div');d.className=cls;if(css)d.style.cssText=css;if(html!=null)d.innerHTML=html;p.appendChild(d);return d;};
const A=(p,css,html,cls)=>$(p,'a '+(cls||''),css,html);
const PLAN=window.PLAN,META=window.META||{};window.__miss=[];const TOTAL=PLAN[PLAN.length-1].start+PLAN[PLAN.length-1].duration;

// caption words (absolute narration time)
const words=[...document.querySelectorAll('.caption-word')].map(w=>({t:+w.dataset.wordStart,x:w.textContent.toLowerCase().replace(/[^\p{L}\p{N}]/gu,'')}));
const T=(i,re,n,fb)=>{const s=PLAN[i].start,e=s+PLAN[i].duration;const m=words.filter(w=>w.t>=s&&w.t<e&&re.test(w.x));if(!m[n||0])window.__miss.push({scene:PLAN[i].id,re:String(re),n:n||0});return m[n||0]?m[n||0].t:s+(fb==null?.5:fb);};

// ---------- helpers ----------
function head(sc,l1,l2,col,t,o){o=o||{};const y=o.y==null?250:o.y,size=o.size||118;
 const h=A(sc,`left:60px;top:${y}px;width:960px;font:900 ${size}px/1 Inter;letter-spacing:-.05em;z-index:5`);const sp=[];
 [[l1,K],[l2,col]].forEach(([txt,c])=>{if(!txt)return;const line=$(h,'hl','color:'+c);txt.split(' ').forEach(w=>{const s=$(line,'hw','','<i>'+w+'</i>');sp.push(s.firstChild);});});
 tl.fromTo(sp,{yPercent:120,rotation:6},{yPercent:0,rotation:0,duration:.55,ease:'back.out(1.5)',stagger:.07},t);
 sfx('hit',t+.05,.9);
 // glitch flicker on land
 tl.fromTo(h,{x:0},{x:-10,duration:.04,yoyo:true,repeat:3,ease:'none'},t+.45);
 return h;}
const pop=(e,t,o)=>{o=o||{};tl.fromTo(e,{scale:o.s||.3,opacity:0,rotation:o.r||0},{scale:1,opacity:1,rotation:0,duration:o.d||.5,ease:'back.out(2)'},t);};
const slide=(e,t,x,y,d)=>tl.fromTo(e,{x,y,opacity:0},{x:0,y:0,opacity:1,duration:d||.55,ease:'power3.out'},t);
function type(node,text,t,dur,every){const o={n:0};node.textContent='';tl.to(o,{n:text.length,duration:dur,ease:'none',onUpdate(){node.textContent=text.slice(0,Math.round(o.n));}},t);
 const step=Math.max(.06,dur/(text.length/(every||3)));for(let k=t;k<t+dur;k+=step)sfx('key',k,.55);}
function count(node,to,t,dur,fmt,tick){const o={v:0};node.textContent=fmt(0);tl.to(o,{v:to,duration:dur,ease:'power2.out',onUpdate(){node.textContent=fmt(o.v);}},t);
 if(tick)for(let k=t;k<t+dur;k+=.11)sfx('tick',k,.35);}
function check(p,css,size,col,t){const s=$(p,'a',css,`<svg width="${size}" height="${size}" viewBox="0 0 40 40"><path d="M6 21l9 9 19-21" fill="none" stroke="${col}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>`);
 tl.to(s.querySelector('path'),{strokeDashoffset:0,duration:.3,ease:'power2.out'},t);return s;}
function burst(sc,cx,cy,t,n,cols,r){const r0=r||260;for(let i=0;i<n;i++){const a=rnd()*Math.PI*2,d=r0*(.45+rnd()*.7),s=10+rnd()*16;
 const e=A(sc,`left:${cx}px;top:${cy}px;width:${s}px;height:${s*(rnd()>.5?1:.45)}px;background:${cols[i%cols.length]};border:2px solid ${K};opacity:0`);
 tl.fromTo(e,{x:0,y:0,scale:0,opacity:1,rotation:0},{x:Math.cos(a)*d,scale:1,rotation:rnd()*540,duration:.9,ease:'power2.out'},t);
 tl.fromTo(e,{y:0},{y:Math.sin(a)*d+140,duration:.9,ease:'power1.in'},t);tl.to(e,{opacity:0,duration:.25},t+.7);}
 sfx('sparkle',t,.8);}
function cursor(sc,x,y){const c=A(sc,`left:${x}px;top:${y}px;z-index:50;opacity:0`,'<svg width="70" height="86" viewBox="0 0 24 30"><path d="M3 2l17 14-8 1.5 5 9-3.5 2-5-9-6 5z" fill="#fff" stroke="#0d0d0d" stroke-width="2" stroke-linejoin="round"/></svg>');return c;}
function moveTo(c,t,x,y,d){tl.to(c,{x:x,y:y,opacity:1,duration:d||.6,ease:'power2.inOut'},t);}
function ripple(sc,cx,cy,t,col){const r=A(sc,`left:${cx-40}px;top:${cy-40}px;width:80px;height:80px;border-radius:50%;border:6px solid ${col||O};opacity:0`);
 tl.fromTo(r,{scale:.2,opacity:1},{scale:3,opacity:0,duration:.55,ease:'power2.out'},t);sfx('click',t,.9);}
function frame(sc,css,w,h,img,ix,iy,iw){const f=A(sc,css+`;width:${w}px`,'','card');f.style.overflow='hidden';
 $(f,'bar','','<i></i><i></i><i></i>');const s=$(f,'shot',`height:${h}px`,`<img src="${img}" style="left:${ix}px;top:${iy}px;width:${iw}px">`);return {f,s};}
function ring(sc,css,t,col,w,h){const r=A(sc,css+`;width:${w}px;height:${h}px;border:6px solid ${col};border-radius:10px;opacity:0`);
 tl.fromTo(r,{scale:1.5,opacity:0},{scale:1,opacity:1,duration:.4,ease:'back.out(2)'},t);sfx('tick',t,.8);return r;}
function stamp(sc,css,txt,col,t,rot,size){const s=A(sc,css+`;border:8px solid ${col};color:${col};padding:10px 26px;font:900 ${size||54}px Inter;letter-spacing:-.02em;background:rgba(255,255,255,.88);z-index:40;white-space:nowrap`,txt);
 tl.fromTo(s,{scale:2.2,rotation:rot-16,opacity:0},{scale:1,rotation:rot,opacity:1,duration:.22,ease:'power4.in'},t);
 tl.fromTo(s,{x:0},{x:6,duration:.04,yoyo:true,repeat:5,ease:'none'},t+.22);sfx('stamp',t+.2,1);return s;}

// ---------- persistent shell ----------
const bg=document.getElementById('bg');
(function(){const g=$(bg,'a','inset:0');
 const shapes=[];for(let i=0;i<14;i++){const k=i%3,x=rnd()*1040,y=260+rnd()*1200,s=18+rnd()*34;
  const e=A(g,`left:${x}px;top:${y}px;width:${s}px;height:${s}px;opacity:.35;`,k==0?`<svg width="${s}" height="${s}" viewBox="0 0 20 20"><path d="M10 0v20M0 10h20" stroke="${K}" stroke-width="3"/></svg>`:k==1?`<div style="width:100%;height:100%;border:3px solid ${i%2?O:B};border-radius:50%"></div>`:`<div style="width:100%;height:100%;border:3px solid ${K};transform:rotate(45deg)"></div>`);
  tl.fromTo(e,{y:0,rotation:0},{y:(rnd()>.5?1:-1)*(120+rnd()*160),rotation:180,duration:TOTAL,ease:'none'},0);}
 const beat=60/(META.bpm||126);for(let t=0;t<TOTAL;t+=beat)tl.fromTo('#bgdots',{opacity:.62},{opacity:.3,duration:beat*.9,ease:'power2.out'},t);
 tl.fromTo('#bgdots2',{backgroundPosition:'0px 0px'},{backgroundPosition:'160px -160px',duration:TOTAL,ease:'none'},0);})();
tl.fromTo('#progf',{scaleX:0},{scaleX:1,duration:TOTAL,ease:'none'},0);
tl.fromTo('#tk',{x:0},{x:-1500,duration:TOTAL,ease:'none'},0);
document.querySelectorAll('.caption').forEach(c=>{const s=+c.dataset.start,e=s+ +c.dataset.duration;tl.set(c,{opacity:1},s);tl.set(c,{opacity:0},e);
 c.querySelectorAll('.caption-word').forEach(w=>{tl.set(w,{color:O},+w.dataset.wordStart);tl.set(w,{color:'#ffffff'},+w.dataset.wordEnd);});});

// Cảnh kết chuẩn: avatar, tên kênh, nút CTA, thẻ Theo dõi bấm được.
// Dùng: B_['outro']=(sc,t0,d,i)=>outro(sc,t0,d,{cta:'Câu CTA ngắn'})
function outro(sc,t0,d,o){o=o||{};
 const av=A(sc,`left:390px;top:330px;width:300px;height:300px;border-radius:50%;overflow:hidden;border:8px solid ${K};box-shadow:12px 14px 0 ${O}`,'<img src="tiktok-avatar.jpg" style="width:100%;height:100%;object-fit:cover">');
 tl.fromTo(av,{scale:0,rotation:-180},{scale:1,rotation:0,duration:.7,ease:'back.out(1.6)'},t0+.2);sfx('pop',t0+.3);
 [1,2,3].forEach(k=>{const r=A(sc,`left:390px;top:330px;width:300px;height:300px;border-radius:50%;border:5px solid ${[O,B,K][k-1]};opacity:0`);tl.fromTo(r,{scale:1,opacity:.9},{scale:1+k*.5,opacity:0,duration:1,ease:'power2.out'},t0+.8+k*.18);});
 head(sc,'EDITOR','HUY',O,t0+.8,{y:700,size:124});
 const cta=A(sc,`left:130px;top:1040px;width:820px;text-align:center;padding:16px 0;background:${B};color:#fff;border:5px solid ${K};border-radius:50px;font:900 46px Inter;box-shadow:8px 9px 0 ${K}`,(o.cta||'Xem thêm video mới'));
 slide(cta,t0+1.8,0,60);sfx('whoosh',t0+1.8,.7);
 const fc=A(sc,'left:150px;top:1200px;width:780px;height:150px;display:flex;align-items:center;padding:0 30px;gap:24px','','card');
 $(fc,'','width:90px;height:90px;border-radius:50%;overflow:hidden;border:4px solid '+K,'<img src="tiktok-avatar.jpg" style="width:100%;height:100%;object-fit:cover">');
 $(fc,'','flex:1','<div style="font:900 31px Inter;white-space:nowrap">EDITOR HUY</div>');
 const fb=$(fc,'',`position:relative;background:${O};color:#fff;border:4px solid ${K};border-radius:14px;padding:14px 26px;font:900 32px Inter;width:250px;height:70px;text-align:center`,'');
 const fb1=$(fb,'a','left:0;right:0;top:11px','Theo dõi'),fb2=$(fb,'a','left:0;right:0;top:11px;opacity:0','Đang theo dõi ✓');
 pop(fc,t0+2.4,{s:.5});
 const cur=cursor(sc,980,1500);moveTo(cur,t0+3.1,820,1250,.7);ripple(sc,880,1275,t0+3.9);
 tl.to(fb,{scale:.88,duration:.1,yoyo:true,repeat:1},t0+3.9);tl.set(fb,{backgroundColor:K},t0+3.95);tl.set(fb1,{opacity:0},t0+3.95);tl.set(fb2,{opacity:1},t0+3.95);
 for(let k=0;k<7;k++){const h=A(sc,`left:${640+rnd()*300}px;top:1200px;font-size:${44+rnd()*30}px;color:${[R,O,B][k%3]};opacity:0`,'♥');
  tl.fromTo(h,{y:0,opacity:1,scale:.4},{y:-340-rnd()*160,x:(rnd()-.5)*120,opacity:0,scale:1.1,duration:1.4,ease:'power1.out'},t0+4+k*.12);}
 sfx('chime',t0+4,.8);burst(sc,540,480,t0+.9,22,[O,B,K,Y],340);
}
// ---------- scenes ----------
const B_={};
