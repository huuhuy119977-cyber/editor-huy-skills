(function(){
const O='#ff4a1c',B='#2a3cff',R='#e0202a',K='#0d0d0d',G='#1fa855',Y='#ffb400';
const stage=document.getElementById('stage');
const tl=gsap.timeline({paused:true});window.__timelines=window.__timelines||{};window.__timelines['mp-video']=tl;
gsap.defaults({force3D:false});
window.__sfx=[];const sfx=(n,t,v=1)=>window.__sfx.push({n,t:+(+t).toFixed(3),v});
let seed=7;const rnd=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const $=(p,cls,css,html)=>{const d=document.createElement('div');d.className=cls;if(css)d.style.cssText=css;if(html!=null)d.innerHTML=html;p.appendChild(d);return d;};
const A=(p,css,html,cls)=>$(p,'a '+(cls||''),css,html);
const PLAN=window.PLAN;const TOTAL=PLAN[PLAN.length-1].start+PLAN[PLAN.length-1].duration;

// caption words (absolute narration time)
const words=[...document.querySelectorAll('.caption-word')].map(w=>({t:+w.dataset.wordStart,x:w.textContent.toLowerCase().replace(/[^\p{L}\p{N}]/gu,'')}));
const T=(i,re,n,fb)=>{const s=PLAN[i].start,e=s+PLAN[i].duration;const m=words.filter(w=>w.t>=s&&w.t<e&&re.test(w.x));return m[n||0]?m[n||0].t:s+(fb==null?.5:fb);};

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
 const beat=60/126;for(let t=0;t<TOTAL;t+=beat)tl.fromTo('#bgdots',{opacity:.62},{opacity:.3,duration:beat*.9,ease:'power2.out'},t);
 tl.fromTo('#bgdots2',{backgroundPosition:'0px 0px'},{backgroundPosition:'160px -160px',duration:TOTAL,ease:'none'},0);})();
tl.fromTo('#progf',{scaleX:0},{scaleX:1,duration:TOTAL,ease:'none'},0);
tl.fromTo('#tk',{x:0},{x:-1500,duration:TOTAL,ease:'none'},0);
document.querySelectorAll('.caption').forEach(c=>{const s=+c.dataset.start,e=s+ +c.dataset.duration;tl.set(c,{opacity:1},s);tl.set(c,{opacity:0},e);
 c.querySelectorAll('.caption-word').forEach(w=>{tl.set(w,{color:O},+w.dataset.wordStart);tl.set(w,{color:'#ffffff'},+w.dataset.wordEnd);});});

// ---------- scenes ----------
const B_={};
B_['intro-stars']=(sc,t0,d)=>{
 head(sc,'DÙNG AI CODE','NHƯ KỸ SƯ',B,t0+.1);
 const c=A(sc,'left:290px;top:520px;width:500px;height:500px');
 const orbit=A(sc,'left:140px;top:370px;width:800px;height:800px');
 [[0,O],[60,B],[120,K],[180,O],[240,B],[300,K]].forEach(([a,col])=>{const r=a*Math.PI/180;A(orbit,`left:${380+Math.cos(r)*300}px;top:${380+Math.sin(r)*300}px;width:34px;height:34px;background:${col};border:4px solid ${K};transform:rotate(${a}deg)`);});
 tl.fromTo(orbit,{rotation:0,scale:.2,opacity:0},{rotation:360,scale:1,opacity:1,duration:d,ease:'none'},t0+.5);
 const star=A(c,'inset:0',`<svg viewBox="0 0 100 100" width="500" height="500"><polygon points="50,6 62,36 94,38 69,58 78,90 50,72 22,90 31,58 6,38 38,36" fill="${O}" stroke="${K}" stroke-width="3" stroke-linejoin="round"/></svg>`);
 tl.fromTo(star,{scale:0,rotation:-120},{scale:1,rotation:0,duration:.7,ease:'back.out(1.7)'},t0+.5);sfx('pop',t0+.55);
 for(let i=0;i<16;i++){const a=i*22.5;const ray=A(c,`left:247px;top:520px;width:6px;height:0;background:${K};transform-origin:3px -270px;transform:rotate(${a}deg)`);
  tl.fromTo(ray,{height:0,opacity:0},{height:60,opacity:1,duration:.3,ease:'back.out(3)'},t0+1+i*.02);}
 const num=A(sc,'left:0;width:1080px;top:1010px;text-align:center;font:900 230px/1 Inter;letter-spacing:-.07em');
 count(num,286,t0+1.0,1.8,v=>Math.round(v)+'K+',true);pop(num,t0+1,{s:.6,d:.4});
 const lab=A(sc,'left:0;width:1080px;top:1250px;text-align:center;font:900 54px Inter;letter-spacing:.04em;color:'+O,'GITHUB STARS');slide(lab,t0+2.2,0,40);
 const vc=A(sc,'left:140px;top:1340px;width:800px;height:120px');
 const v1=A(vc,'left:0;top:10px;font:900 64px Inter;letter-spacing:-.03em;color:'+K,'VIBE CODING');
 const line=A(vc,`left:0;top:48px;height:12px;width:0;background:${R}`);
 const tt=T(0,/k/,0,3.9);
 tl.fromTo(v1,{opacity:0,y:30},{opacity:1,y:0,duration:.4},t0+3.2);
 tl.to(line,{width:430,duration:.35,ease:'power3.out'},T(0,/thực/,0,4.8));sfx('whoosh',T(0,/thực/,0,4.8),.7);
 const eng=A(vc,`left:450px;top:0;padding:4px 22px;background:${O};color:#fff;border:5px solid ${K};font:900 70px Inter;letter-spacing:-.03em;box-shadow:8px 9px 0 ${K}`,'→ ENGINEERING');
 tl.fromTo(eng,{scale:2,rotation:-10,opacity:0},{scale:1,rotation:-3,opacity:1,duration:.25,ease:'power4.in'},T(0,/kỹ/,0,4.9)+.5);sfx('stamp',T(0,/kỹ/,0,4.9)+.7);
 burst(sc,820,1400,T(0,/kỹ/,0,4.9)+.7,18,[O,B,K],200);
};
B_['intro-audience']=(sc,t0,d,i)=>{
 head(sc,'CLAUDE · CODEX','GITHUB COPILOT',R,t0+.1,{size:100});
 const {f,s}=frame(sc,'left:90px;top:560px',900,520,'images/shot-1.jpg',-200,-170,1100);
 tl.fromTo(f,{y:120,rotation:-5,opacity:0,scale:.85},{y:0,rotation:0,opacity:1,scale:1,duration:.7,ease:'back.out(1.4)'},t0+.5);sfx('whoosh',t0+.45);
  ring(f,'left:586px;top:172px;z-index:5',t0+1.4,O,285,56);
 ring(f,'left:586px;top:352px;z-index:5',t0+2.1,B,285,36);
 const names=[['✳','Claude Code',O,/claude/],['›_','Codex',B,/codex/],['{ }','GitHub Copilot',K,/copilot|github/]];
 names.forEach(([ic,nm,col,re],k)=>{const x=60+k*330,from=[-500,0,500][k];
  const card=A(sc,`left:${x}px;top:1160px;width:300px;height:210px;text-align:center;padding-top:34px`,`<div style="font:900 70px Inter;color:${col}">${ic}</div><div style="font:900 31px Inter;margin-top:16px">${nm}</div>`,'card');
  const tt=T(i,re,0,2.6+k*.8);
  tl.fromTo(card,{x:from,y:k==1?300:0,rotation:from/40,opacity:0},{x:0,y:0,rotation:0,opacity:1,duration:.6,ease:'back.out(1.5)'},tt);sfx('pop',tt+.3);
  tl.to(card,{y:-14,duration:.5,yoyo:true,repeat:1,ease:'sine.inOut'},tt+.7);});
 const cur=cursor(sc,200,820);moveTo(cur,t0+1.2,640,690,.7);moveTo(cur,t0+2.4,300,1250,.8);ripple(sc,640,730,t0+1.9);
};
B_['intro-position']=(sc,t0,d,i)=>{
 head(sc,'AI CÓ QUY TRÌNH','KHÔNG VIBE CODING',O,t0+.1,{size:92});
 const chat=A(sc,'left:90px;top:520px;width:900px;height:250px;padding:30px 36px','','card');
 $(chat,'','font:900 24px Inter;letter-spacing:.14em;color:'+O,'BẠN YÊU CẦU');
 const txt=$(chat,'mono','font-size:46px;margin-top:26px;height:60px','');
 const btn=A(chat,`right:30px;bottom:26px;width:70px;height:70px;border-radius:50%;background:${K};color:#fff;text-align:center;font:900 40px/70px Inter`,'↑');
 tl.fromTo(chat,{y:-60,opacity:0},{y:0,opacity:1,duration:.5,ease:'back.out(1.6)'},t0+.5);
 type(txt,'“Xây tính năng này”',t0+.9,1.2,2);
 tl.to(btn,{scale:.8,duration:.1,yoyo:true,repeat:1},t0+2.3);ripple(sc,925,745,t0+2.3,K);
 const rows=[['01','Hiểu đúng yêu cầu',O],['02','Làm từng bước nhỏ',B],['03','Kiểm tra rồi review',G]];
 rows.forEach(([n,tx,col],k)=>{const y=840+k*140,tt=t0+2.6+k*.55;
  const r=A(sc,`left:90px;top:${y}px;width:900px;height:112px;padding:0 34px;display:flex;align-items:center;gap:28px;overflow:hidden`,`<b style="font:900 36px Inter;color:${col}">${n}</b><span style="font:900 38px Inter">${tx}</span>`,'card');
  const fill=A(r,`left:0;bottom:0;height:10px;width:100%;background:${col};transform-origin:left`);
  slide(r,tt,-300,0);tl.fromTo(fill,{scaleX:0},{scaleX:1,duration:.5,ease:'power2.out'},tt+.2);
  check(r,'right:34px;top:32px',50,G,tt+.55);sfx('tick',tt+.6,.9);});
 const vb=A(sc,`left:130px;top:1310px;padding:6px 26px;border:5px dashed ${R};color:${R};font:900 56px Inter;transform:rotate(-4deg)`,'VIBE CODING');
 const x=A(vb,`left:-12px;top:30px;height:10px;width:0;background:${R}`);
 pop(vb,T(i,/vibe/,0,4.4),{s:1.6});tl.to(x,{width:'110%',duration:.3},T(i,/vibe/,0,4.4)+.5);
 const ok=A(sc,`left:520px;top:1300px;padding:8px 28px;background:${G};color:#fff;border:5px solid ${K};font:900 52px Inter;box-shadow:8px 9px 0 ${K};transform:rotate(3deg)`,'CÓ QUY TRÌNH ✓');
 pop(ok,T(i,/vibe/,0,4.4)+.7,{s:1.8});sfx('chime',T(i,/vibe/,0,4.4)+.8,.8);
};
B_['intro-social']=(sc,t0,d,i)=>{
 head(sc,'CỘNG ĐỒNG','RẤT ĐÁNG CHÚ Ý',B,t0+.1,{size:106});
 const mk=(x,col,ic,lab,val,suffix,tt,fmt)=>{const c=A(sc,`left:${x}px;top:540px;width:450px;height:430px;text-align:center;padding-top:36px`,'','card');
  $(c,'',`font:900 100px Inter;color:${col}`,ic);const n=$(c,'','font:900 130px/1 Inter;letter-spacing:-.07em;margin-top:6px','');$(c,'',`font:900 40px Inter;letter-spacing:.06em;margin-top:14px;color:${col}`,lab);
  pop(c,tt,{s:.5,r:-6});count(n,val,tt+.3,1.4,v=>fmt(v)+suffix,true);burst(sc,x+225,540,tt+1.7,14,[col,K,Y],180);return c;};
 mk(60,O,'★','STARS',286,'K+',t0+.6,v=>Math.round(v));
 mk(570,B,'⑂','FORKS',24,'K',t0+1.3,v=>Math.round(v));
 const chart=A(sc,'left:60px;top:1030px;width:960px;height:360px','','card');
 const vals=[8,12,15,19,24,33,41,55,70,88,100];
 vals.forEach((v,k)=>{const bar=A(chart,`left:${36+k*82}px;bottom:34px;width:58px;height:${v*2.6}px;background:${k==vals.length-1?O:K};transform-origin:bottom;border:3px solid ${K}`);
  tl.fromTo(bar,{scaleY:0},{scaleY:1,duration:.45,ease:'back.out(1.3)'},t0+2.4+k*.1);sfx('tick',t0+2.4+k*.1,.4);});
 tl.fromTo(chart,{y:60,opacity:0},{y:0,opacity:1,duration:.5,ease:'power3.out'},t0+2.2);
 A(chart,'left:30px;top:20px;font:900 24px Inter;letter-spacing:.1em;color:#666','GITHUB · 12/10/2026');
 const trend=A(sc,`left:700px;top:1075px;padding:6px 20px;background:${G};color:#fff;font:900 34px Inter;border:4px solid ${K};transform:rotate(4deg)`,'▲ TĂNG MẠNH');pop(trend,t0+3.9,{s:1.6});
};
B_['intro-scope']=(sc,t0,d,i)=>{
 head(sc,'TỪ YÊU CẦU','ĐẾN REVIEW CODE',R,t0+.1,{size:102});
 const items=[['Làm rõ yêu cầu','grill-with-docs',/rõ/],['Viết đặc tả','to-spec',/đặc/],['Chia nhỏ công việc','to-tickets',/chia/],['Triển khai','implement',/triển/],['Review code','code-review',/review/]];
 const x0=130,y0=560,gap=172;
 const line=A(sc,`left:${x0-5}px;top:${y0+40}px;width:10px;height:0;background:${K}`);tl.to(line,{height:gap*4,duration:d-2.2,ease:'none'},t0+.9);
 const pk=A(sc,`left:${x0-17}px;top:${y0+28}px;width:34px;height:34px;border-radius:50%;background:${O};border:4px solid ${K};z-index:5`);tl.to(pk,{y:gap*4,duration:d-2.2,ease:'none'},t0+.9);
 items.forEach(([tx,sk,re],k)=>{const y=y0+k*gap,tt=T(i,re,0,1+k*1.2);
  const n=A(sc,`left:${x0-45}px;top:${y}px;width:90px;height:90px;border-radius:50%;background:${[O,B,K,O,B][k]};color:#fff;border:5px solid ${K};text-align:center;font:900 44px/80px Inter;z-index:4`,'0'+(k+1));
  pop(n,tt-.1,{s:.2});
  const c=A(sc,`left:230px;top:${y-12}px;width:780px;height:114px;padding:0 32px;display:flex;align-items:center;justify-content:space-between`,`<span style="font:900 42px Inter">${tx}</span><span class="mono" style="font-size:26px;background:${K};color:#fff;padding:8px 14px;border-radius:8px">${sk}</span>`,'card');
  slide(c,tt,300,0,.5);sfx('whoosh',tt,.6);sfx('pop',tt+.3,.7);check(sc,`left:${x0+62}px;top:${y+4}px;z-index:6`,50,G,tt+.55);});
 stamp(sc,'left:260px;top:1430px','KHÔNG CHỈ VIẾT CODE',R,Math.min(T(i,/review/,0,6.6)+.8,t0+d-.7),-4,46);
};
B_['modular']=(sc,t0,d,i)=>{
 head(sc,'NHỎ GỌN','DỄ KẾT HỢP',O,t0+.1);
 const cols=[O,B,K],labs=['01','02','03'],names=['Chọn skill','Chỉnh sửa','Kết hợp'];
 const from=[[-700,-200],[0,900],[700,-200]];
 const blocks=cols.map((c,k)=>{const b=A(sc,`left:${100+k*300}px;top:600px;width:270px;height:270px;background:${c};border:5px solid ${K};border-radius:26px;box-shadow:9px 11px 0 ${K};color:#fff;text-align:center;padding-top:50px`,`<div style="font:900 90px Inter">${labs[k]}</div><div style="font:900 32px Inter;margin-top:10px">${names[k]}</div>`);
  tl.fromTo(b,{x:from[k][0],y:from[k][1],rotation:k*30-30,opacity:0},{x:0,y:0,rotation:0,opacity:1,duration:.55,ease:'back.out(1.4)'},t0+.5+k*.2);sfx('whoosh',t0+.45+k*.2,.7);sfx('hit',t0+.95+k*.2,.8);return b;});
 const grp=A(sc,'left:0;top:0;width:1080px;height:1000px;pointer-events:none');
 blocks.forEach(b=>{tl.to(b,{scale:1.06,duration:.18,yoyo:true,repeat:1},t0+1.7);});sfx('stamp',t0+1.75,.9);
 const bar=A(sc,`left:100px;top:960px;width:870px;height:150px;background:${O};border:5px solid ${K};border-radius:20px;box-shadow:9px 11px 0 ${K};color:#fff;text-align:center;font:900 52px/150px Inter`,'QUY TRÌNH CỦA BẠN');
 tl.fromTo(bar,{scaleX:0,transformOrigin:'left'},{scaleX:1,duration:.5,ease:'power3.out'},t0+1.95);sfx('whoosh',t0+1.95,.7);
 burst(sc,540,1035,t0+2.4,14,[O,B,K,Y],240);
};
B_['clarify']=(sc,t0,d,i)=>{
 head(sc,'TRƯỚC KHI CODE','HỎI CHO RÕ',B,t0+.1,{size:102});
 A(sc,'left:190px;top:700px',`<svg width="700" height="420" viewBox="0 0 700 420"><polygon points="0,0 700,0 440,240 440,420 260,420 260,240" fill="#fff" stroke="${K}" stroke-width="7" stroke-linejoin="round"/></svg>`);
 const qs=[[100,'#ff4a1c'],[230,B],[360,K],[480,O],[600,B]];
 qs.forEach(([x,c],k)=>{const q=A(sc,`left:${190+x-30}px;top:${560}px;width:76px;height:76px;border-radius:50%;background:${c};color:#fff;border:5px solid ${K};text-align:center;font:900 52px/66px Inter`,'?');
  const tt=t0+.5+k*.22;tl.fromTo(q,{y:-100,opacity:0,scale:1},{y:150,opacity:1,duration:.4,ease:'power2.in'},tt);
  tl.to(q,{x:(350-x)*0.9,y:380,scale:.3,duration:.45,ease:'power2.in'},tt+.4);tl.to(q,{opacity:0,duration:.1},tt+.85);sfx('pop',tt+.1,.6);});
 const doc=A(sc,'left:290px;top:1080px;width:500px;height:300px;padding:30px','','card');
 [0,1,2].forEach(k=>{const l=$(doc,'',`height:18px;background:${[O,B,K][k]};margin-bottom:22px;width:${[90,70,100][k]}%;transform-origin:left`);tl.fromTo(l,{scaleX:0},{scaleX:1,duration:.3},t0+1.7+k*.2);});
 $(doc,'','font:900 36px Inter;margin-top:8px;color:'+G,'YÊU CẦU RÕ RÀNG');
 pop(doc,t0+1.5,{s:.4});check(sc,'left:740px;top:1050px;z-index:5',90,G,t0+2.3);sfx('chime',t0+2.3,.8);
};
B_['grill']=(sc,t0,d,i)=>{
 head(sc,'GRILL-ME','HỎI ĐẾN GỐC',R,t0+.1,{size:124});
 const {f,s}=frame(sc,'left:90px;top:540px',900,420,'images/shot-2.jpg',-40,-330,1100);
 tl.fromTo(f,{x:-400,opacity:0,rotation:-4},{x:0,opacity:1,rotation:0,duration:.55,ease:'power3.out'},t0+.35);sfx('whoosh',t0+.3);
 const hl=A(s,`left:20px;top:14px;width:420px;height:50px;background:${Y};mix-blend-mode:multiply;transform-origin:left`);
 tl.fromTo(hl,{scaleX:0},{scaleX:1,duration:.5,ease:'power2.out'},t0+.9);sfx('tick',t0+1);
 const cmd=A(sc,`left:90px;top:1000px;padding:12px 28px;background:${K};color:${Y};border-radius:12px;font-size:44px`,'','mono');
 const tx=$(cmd,'','','');type(tx,'/grill-me',t0+1.1,.7,1);
 const qs=['Mục tiêu là gì?','Ai sẽ dùng nó?','Điều gì khác đi?'];
 qs.forEach((q,k)=>{const b=A(sc,`left:${k%2?400:90}px;top:${1130+k*108}px;padding:14px 28px;border-radius:${k%2?'24px 24px 4px 24px':'24px 24px 24px 4px'};background:${k%2?O:'#fff'};color:${k%2?'#fff':K};border:4px solid ${K};font:900 38px Inter;box-shadow:6px 7px 0 ${K}`,q);
  pop(b,t0+1.4+k*.5,{s:.4});sfx('pop',t0+1.45+k*.5,.7);});
};
B_['docs']=(sc,t0,d,i)=>{
 head(sc,'GRILL-WITH-DOCS','GHI LẠI QUYẾT ĐỊNH',O,t0+.1,{size:84});
 const doc=A(sc,'left:230px;top:560px;width:620px;height:760px;padding:34px 40px','','card');
 $(doc,'mono','font-size:34px;color:'+B,'📄 CONTEXT.md');
 const labs=[['THUẬT NGỮ',B,-500,700],['QUYẾT ĐỊNH',O,500,860],['BỐI CẢNH',K,-500,1020]];
 labs.forEach(([tx,c,fx,y],k)=>{const tt=t0+.9+k*.65;
  const slot=A(sc,`left:270px;top:${660+k*190}px;width:540px;height:150px;border:4px dashed #999;border-radius:14px`);
  const chip=A(sc,`left:290px;top:${680+k*190}px;width:500px;height:110px;background:${c};color:#fff;border:4px solid ${K};border-radius:14px;box-shadow:6px 7px 0 ${K};font:900 40px/102px Inter;text-align:center`,tx);
  tl.fromTo(chip,{x:fx,rotation:fx/60,opacity:0},{x:0,rotation:0,opacity:1,duration:.5,ease:'back.out(1.4)'},tt);sfx('whoosh',tt,.6);sfx('hit',tt+.4,.7);
  const ln=A(sc,`left:290px;top:${800+k*190}px;height:12px;width:300px;background:${K};opacity:.7;transform-origin:left`);tl.fromTo(ln,{scaleX:0},{scaleX:1,duration:.3},tt+.5);});
 stamp(sc,'left:600px;top:1330px','ĐÃ LƯU ✓',G,t0+2.8,5,52);
};
B_['tdd']=(sc,t0,d,i)=>{
 head(sc,'TDD','KIỂM TRA TỪNG BƯỚC',B,t0+.1,{size:84});
 const cx=540,cy=980,r=230,C=2*Math.PI*r;
 const svg=A(sc,'left:0;top:0;width:1080px;height:1920px',`<svg width="1080" height="1920" viewBox="0 0 1080 1920"><circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="#bbb" stroke-width="40"/>`+[[R,0],[G,1],[B,2]].map(([c,k])=>`<circle class="arc" cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${c}" stroke-width="40" stroke-dasharray="${C/3-14} ${C}" stroke-dashoffset="${-k*C/3}" transform="rotate(-90 ${cx} ${cy})" opacity="0"/>`).join('')+'</svg>');
 svg.querySelectorAll('.arc').forEach((a,k)=>{tl.fromTo(a,{opacity:0,attr:{'stroke-width':10}},{opacity:1,attr:{'stroke-width':40},duration:.45,ease:'back.out(2)'},t0+.7+k*.55);sfx('pop',t0+.75+k*.55,.8);});
 const labs=[['RED',R,cx-120,cy-r-130],['GREEN',G,cx+190,cy+r*.55],['REFACTOR',B,cx-420,cy+r*.55]];
 labs.forEach(([tx,c,x,y],k)=>{const l=A(sc,`left:${x}px;top:${y}px;padding:8px 22px;background:${c};color:#fff;border:4px solid ${K};font:900 40px Inter;box-shadow:6px 7px 0 ${K}`,tx);pop(l,t0+.8+k*.55,{s:.3});});
 const ar=A(sc,`left:${cx-24}px;top:${cy-r-24}px;width:48px;height:48px;border-radius:50%;background:${K};border:6px solid #fff;z-index:5`);
 tl.to(ar,{x:0,duration:.01},t0);
 const o={a:0};tl.to(o,{a:Math.PI*2*1.5,duration:d-1.2,ease:'none',onUpdate(){ar.style.transform=`translate(${Math.sin(o.a)*r}px,${(1-Math.cos(o.a))*r}px)`;}},t0+1);
 const mid=A(sc,'left:290px;top:930px;width:500px;text-align:center;font:900 54px/1.05 Inter;letter-spacing:-.03em','TEST<br>TRƯỚC');pop(mid,t0+.6,{s:.4});
 const sub=A(sc,'left:0;width:1080px;top:1310px;text-align:center;font:800 40px Inter;color:#444','Từng bước nhỏ · an toàn');slide(sub,t0+1.5,0,30);
};
B_['red']=(sc,t0,d,i)=>{
 head(sc,'01 / RED','TEST THẤT BẠI',R,t0+.1,{size:110});
 const term=A(sc,`left:80px;top:560px;width:920px;height:600px;background:${K};border-radius:20px;border:4px solid ${K};box-shadow:10px 12px 0 ${R};padding:34px 40px;overflow:hidden`,'');
 $(term,'mono','font-size:24px;color:#888;margin-bottom:22px','TEST / EXPECTATION');
 const code=$(term,'mono','font-size:40px;color:#fff;line-height:1.5;height:130px','');
 type(code,'expect(result)\n.toBe(expected)',t0+.45,.9,2);code.style.whiteSpace='pre';
 const fail=A(term,`left:40px;top:330px;right:40px;padding:22px 30px;background:${R};color:#fff;border-radius:12px;font-size:46px`,'×  FAIL — Chưa đúng hành vi','mono');
 tl.fromTo(fail,{opacity:0,y:30},{opacity:1,y:0,duration:.2},t0+1.5);sfx('buzz',t0+1.5,.9);
 tl.fromTo(term,{x:0},{x:12,duration:.05,yoyo:true,repeat:7,ease:'none'},t0+1.5);
 const fl=A(sc,`inset:0;background:${R};z-index:55;opacity:0`);tl.fromTo(fl,{opacity:.5},{opacity:0,duration:.35},t0+1.5);
 stamp(sc,'left:230px;top:1230px','VIẾT TEST TRƯỚC',R,t0+1.7,-3,54);
};
B_['green']=(sc,t0,d,i)=>{
 head(sc,'02 / GREEN','CODE CHẠY QUA',G,t0+.1,{size:110});
 const term=A(sc,`left:80px;top:560px;width:920px;height:560px;background:${K};border-radius:20px;box-shadow:10px 12px 0 ${G};padding:40px`,'');
 ['Đúng kết quả','Đúng hành vi','Test chạy qua'].forEach((tx,k)=>{const r=A(term,`left:40px;right:40px;top:${50+k*150}px;height:112px;background:#122017;border:3px solid ${G};border-radius:12px;color:#fff;font-size:44px;padding:0 34px;display:flex;align-items:center`,'<span style="color:'+G+';margin-right:26px">✓</span>'+tx,'mono');
  slide(r,t0+.5+k*.35,-500,0,.4);sfx('chime',t0+.7+k*.35,.6);});
 burst(sc,540,1130,t0+1.6,24,[G,Y,B,O],300);
 stamp(sc,'left:280px;top:1250px','TEST XANH ✓',G,t0+1.5,3,56);
};
B_['refactor']=(sc,t0,d,i)=>{
 head(sc,'03 / REFACTOR','CẢI THIỆN CẤU TRÚC',B,t0+.1,{size:84});
 const W_=940,H_=620;const box=A(sc,'left:70px;top:540px;width:'+W_+'px;height:'+H_+'px','','card');
 const mess=[[120,100],[640,70],[400,260],[760,360],[160,420],[560,500]],tidy=[[130,90],[390,90],[650,90],[130,420],[390,420],[650,420]];
 const lines=[[0,3],[0,2],[1,4],[2,5],[3,4],[1,5],[2,4],[0,5]],tl_=[[0,1],[1,2],[3,4],[4,5],[0,3],[1,4],[2,5],[2,5]];
 const svg=$(box,'a','left:0;top:0',`<svg width="${W_}" height="${H_}">${lines.map(()=>`<line stroke="${K}" stroke-width="6" stroke-linecap="round"/>`).join('')}</svg>`);
 const ls=[...svg.querySelectorAll('line')];
 const nodes=mess.map((p,k)=>A(box,`left:0;top:0;width:150px;height:110px;background:${[O,B,K,O,B,K][k]};border:4px solid ${K};border-radius:14px;color:#fff;text-align:center;font:900 30px/102px Inter`,['UI','API','CORE','DB','LOGIC','OUT'][k]));
 const o={p:0};const upd=()=>{nodes.forEach((n,k)=>{const x=mess[k][0]+(tidy[k][0]-mess[k][0])*o.p,y=mess[k][1]+(tidy[k][1]-mess[k][1])*o.p;n.style.transform=`translate(${x}px,${y}px)`;n.dataset.cx=x+75;n.dataset.cy=y+55;});
  ls.forEach((l,k)=>{const a=nodes[lines[k][0]],b=nodes[lines[k][1]],c=nodes[tl_[k][0]],e=nodes[tl_[k][1]];
   const ax=+a.dataset.cx,ay=+a.dataset.cy,bx=+b.dataset.cx,by=+b.dataset.cy,cx_=+c.dataset.cx,cy_=+c.dataset.cy,ex=+e.dataset.cx,ey=+e.dataset.cy;
   l.setAttribute('x1',ax+(cx_-ax)*o.p);l.setAttribute('y1',ay+(cy_-ay)*o.p);l.setAttribute('x2',bx+(ex-bx)*o.p);l.setAttribute('y2',by+(ey-by)*o.p);l.style.opacity=k>5?1-o.p:1;});};
 upd();tl.to(o,{p:1,duration:1,ease:'power3.inOut',onUpdate:upd},t0+.8);sfx('whoosh',t0+.8,.8);
 const lb1=A(box,`left:20px;top:560px;font:900 28px Inter;color:${R}`,'TRƯỚC · RỐI');const lb2=A(box,`right:20px;top:560px;font:900 28px Inter;color:${G};opacity:0`,'SAU · GỌN ✓');
 tl.fromTo(lb2,{opacity:0},{opacity:1,duration:.2},t0+1.8);sfx('chime',t0+1.8,.7);
 pop(box,t0+.3,{s:.7});
};
B_['architecture']=(sc,t0,d,i)=>{
 head(sc,'KIẾN TRÚC','KHẢO SÁT CODE',R,t0+.1,{size:110});
 const nodes=[[540,640,'UI',O],[260,860,'API',B],[820,860,'AUTH',K],[540,1060,'CORE',O],[260,1260,'DB',B],[820,1260,'CACHE',K],[540,1400,'LOG',B]];
 const edges=[[0,1],[0,2],[1,3],[2,3],[3,4],[3,5],[3,6]];
 const svg=A(sc,'left:0;top:0;width:1080px;height:1920px',`<svg width="1080" height="1920">${edges.map(([a,b])=>`<line x1="${nodes[a][0]}" y1="${nodes[a][1]}" x2="${nodes[b][0]}" y2="${nodes[b][1]}" stroke="${K}" stroke-width="6" stroke-dasharray="1" pathLength="1" stroke-dashoffset="1"/>`).join('')}</svg>`);
 svg.querySelectorAll('line').forEach((l,k)=>tl.to(l,{strokeDashoffset:0,duration:.35,ease:'power2.out'},t0+.8+k*.18));
 nodes.forEach(([x,y,tx,c],k)=>{const n=A(sc,`left:${x-95}px;top:${y-50}px;width:190px;height:100px;background:${c};color:#fff;border:5px solid ${K};border-radius:16px;box-shadow:6px 7px 0 ${K};text-align:center;font:900 40px/90px Inter;z-index:3`,tx);pop(n,t0+.6+k*.14,{s:.2});sfx('pop',t0+.6+k*.14,.5);});
 const rad=A(sc,`left:100px;top:700px;width:880px;height:6px;background:${O};box-shadow:0 0 30px ${O};opacity:.9;z-index:2`);
 tl.fromTo(rad,{y:0,opacity:0},{y:700,opacity:.9,duration:1.6,ease:'none'},t0+1.4);sfx('riser',t0+1.2,.6);
 const rg=A(sc,`left:${540-125}px;top:${1060-75}px;width:250px;height:150px;border:7px solid ${Y};border-radius:22px;z-index:4;opacity:0`);
 tl.fromTo(rg,{scale:1.8,opacity:0},{scale:1,opacity:1,duration:.35,ease:'back.out(2)'},t0+2.6);tl.to(rg,{scale:1.1,duration:.35,yoyo:true,repeat:3,ease:'sine.inOut'},t0+3);sfx('tick',t0+2.6,.9);
 const tip=A(sc,`left:620px;top:1130px;padding:10px 22px;background:${Y};border:4px solid ${K};font:900 34px Inter;z-index:5;transform:rotate(-3deg);box-shadow:6px 7px 0 ${K}`,'ĐỀ XUẤT CẢI THIỆN');pop(tip,t0+2.9,{s:.3});
};
B_['control']=(sc,t0,d,i)=>{
 head(sc,'BẠN LÀ NGƯỜI','CHỌN HƯỚNG ĐI',B,t0+.1,{size:104});
 const opts=[['A','Giữ nguyên cấu trúc'],['B','Tách module nhỏ'],['C','Viết lại từ đầu']];
 const cards=opts.map(([l,tx],k)=>{const c=A(sc,`left:90px;top:${590+k*210}px;width:900px;height:170px;padding:0 40px;display:flex;align-items:center;gap:34px`,`<b style="width:90px;height:90px;border-radius:50%;background:${K};color:#fff;text-align:center;font:900 54px/90px Inter">${l}</b><span style="font:900 48px Inter">${tx}</span>`,'card');
  tl.fromTo(c,{x:(k%2?1:-1)*700,opacity:0},{x:0,opacity:1,duration:.5,ease:'back.out(1.3)'},t0+.5+k*.2);sfx('whoosh',t0+.45+k*.2,.5);return c;});
 const cur=cursor(sc,900,520);moveTo(cur,t0+1.3,820,830,.8);ripple(sc,860,880,t0+2.15);
 tl.to(cards[1],{backgroundColor:O,x:-14,y:-10,duration:.2},t0+2.15);tl.to(cards[1].querySelector('span'),{color:'#fff',duration:.1},t0+2.15);
 [0,2].forEach(k=>tl.to(cards[k],{opacity:.35,scale:.97,duration:.3},t0+2.2));
 check(sc,'left:860px;top:775px;z-index:6',90,'#fff',t0+2.4);sfx('chime',t0+2.4,.8);
 stamp(sc,'left:250px;top:1290px','BẠN QUYẾT ĐỊNH',R,t0+2.7,-4,56);
};
B_['setup']=(sc,t0,d,i)=>{
 head(sc,'CÀI → SETUP','BẮT ĐẦU TỪ README',B,t0+.1,{size:88});
 const {f,s}=frame(sc,'left:110px;top:500px',860,300,'images/shot-3.jpg',-30,-250,1100);
 tl.fromTo(f,{y:100,opacity:0,rotation:3},{y:0,opacity:1,rotation:0,duration:.6,ease:'back.out(1.4)'},t0+.4);sfx('whoosh',t0+.35);
 ring(f,'left:30px;top:141px;z-index:5',t0+1.0,O,420,50);
 const term=A(sc,`left:80px;top:850px;width:920px;height:330px;background:${K};border-radius:20px;box-shadow:10px 12px 0 ${B};padding:30px 36px;overflow:hidden`,'');
 const l1=$(term,'mono','font-size:28px;color:#fff;line-height:1.45;height:120px;word-break:break-all','');
 const l2=$(term,'mono','font-size:36px;color:'+Y+';margin-top:30px;height:50px','');
 type(l1,'$ claude plugin install mattpocock-skills@claude-plugins-official',t0+1.2,1.9,3);
 type(l2,'> /setup-matt-pocock-skills',t0+3.4,1.2,2);
 const steps=[['01','Đọc README',O],['02','Cài plugin',B],['03','Chạy setup',G]];
 steps.forEach(([n,tx,c],k)=>{const ch=A(sc,`left:${90+k*310}px;top:1250px;width:290px;height:150px;text-align:center;padding-top:22px`,`<div style="font:900 44px Inter;color:${c}">${n}</div><div style="font:900 30px Inter;margin-top:8px">${tx}</div>`,'card');
  const tt=[t0+1.1,t0+3.3,t0+4.6][k];pop(ch,tt,{s:.3});check(sc,`left:${260+k*310}px;top:1222px;z-index:6`,56,G,tt+.4);sfx('tick',tt+.4,.8);});
};
B_['question']=(sc,t0,d,i)=>{
 head(sc,'BẠN CHỌN','SKILL NÀO TRƯỚC?',O,t0+.1,{size:92});
 const q=A(sc,`left:340px;top:560px;width:400px;height:400px;border-radius:50%;background:${Y};border:6px solid ${K};box-shadow:10px 12px 0 ${K};text-align:center;font:900 300px/380px Inter`,'?');
 tl.fromTo(q,{scale:0,rotation:-90},{scale:1,rotation:0,duration:.6,ease:'back.out(1.8)'},t0+.4);sfx('pop',t0+.45);
 tl.to(q,{rotation:6,duration:.3,yoyo:true,repeat:5,ease:'sine.inOut'},t0+1);
 [['grill-me',90,1040,O],['tdd',420,1180,B],['kiến trúc',640,1040,K]].forEach(([tx,x,y,c],k)=>{const ch=A(sc,`left:${x}px;top:${y}px;background:${c};color:#fff;font-size:44px;border-color:${K}`,tx,'chip');
  pop(ch,t0+1.0+k*.3,{s:.2});sfx('pop',t0+1.05+k*.3,.7);tl.to(ch,{y:-12,duration:.35,yoyo:true,repeat:2,ease:'sine.inOut'},t0+1.6+k*.2);});
 const cur=cursor(sc,900,1400);moveTo(cur,t0+1.5,540,1110,.9);ripple(sc,560,1130,t0+2.4,B);
};
B_['outro']=(sc,t0,d,i)=>{
 const av=A(sc,`left:390px;top:330px;width:300px;height:300px;border-radius:50%;overflow:hidden;border:8px solid ${K};box-shadow:12px 14px 0 ${O}`,'<img src="tiktok-avatar.jpg" style="width:100%;height:100%;object-fit:cover">');
 tl.fromTo(av,{scale:0,rotation:-180},{scale:1,rotation:0,duration:.7,ease:'back.out(1.6)'},t0+.2);sfx('pop',t0+.3);
 [1,2,3].forEach(k=>{const r=A(sc,`left:390px;top:330px;width:300px;height:300px;border-radius:50%;border:5px solid ${[O,B,K][k-1]};opacity:0`);tl.fromTo(r,{scale:1,opacity:.9},{scale:1+k*.5,opacity:0,duration:1,ease:'power2.out'},t0+.8+k*.18);});
 head(sc,'EDITOR','HUY',O,t0+.8,{y:700,size:124});
 const cta=A(sc,`left:130px;top:1040px;width:820px;text-align:center;padding:16px 0;background:${B};color:#fff;border:5px solid ${K};border-radius:50px;font:900 46px Inter;box-shadow:8px 9px 0 ${K}`,'Xem thêm video mới');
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
};

// ---------- build scenes + transitions ----------
const wipes=document.getElementById('wipes');const wcol=[O,K,B];const wd=[...wipes.children];gsap.set(wd,{xPercent:-101});
PLAN.forEach((p,i)=>{
 const sc=document.createElement('div');sc.className='scene clip';sc.id='scene-'+p.id;sc.dataset.start=p.start;sc.dataset.duration=p.duration;sc.dataset.trackIndex=1;stage.insertBefore(sc,document.getElementById('wipes'));
 const cam=$(sc,'cam','');
 tl.set(sc,{opacity:1},p.start);tl.set(sc,{opacity:0},p.start+p.duration);
 tl.fromTo(cam,{scale:1,transformOrigin:'50% 50%'},{scale:1.035,duration:p.duration,ease:'none'},p.start);
 B_[p.id](cam,p.start,p.duration,i);
 if(i>0){const w=wd[i%3];const b=p.start;w.style.background=wcol[i%3];
  tl.fromTo(w,{xPercent:-101},{xPercent:0,duration:.16,ease:'power3.in'},b-.16);tl.to(w,{xPercent:101,duration:.22,ease:'power3.out'},b+.01);sfx('whoosh',b-.17,.8);}
});
sfx('riser',0,.5);
})();
