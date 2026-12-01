// Theme THỦY MẶC — bộ hàm vẽ dùng trong scenes.js (nạp sau lib-head, trước scenes.js).
// Không dùng head() (chữ khối) với theme này; dùng ttl(). Màu: INK mực, SON son, VANG vàng cổ, GIAY giấy, MO mực nhạt.
const INK='#1b1a17',SON='#b3261e',VANG='#9c7a3c',GIAY='#efe6d2',MO='#6b5f4a';
(function(){const d=document.createElement('div');d.innerHTML=`<svg width="0" height="0" style="position:absolute"><defs>
 <filter id="inkf" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency=".045" numOctaves="2" seed="4" result="t"/><feDisplacementMap in="SourceGraphic" in2="t" scale="8"/></filter>
 <filter id="inkr" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="2" result="t"/><feDisplacementMap in="SourceGraphic" in2="t" scale="3.5"/></filter>
 </defs></svg>`;document.getElementById('stage').appendChild(d);})();

// ttl(sc, nhãn, tiêu đề, t, {y,size,w}) — nhãn son giãn chữ + tiêu đề serif; từ bắt đầu bằng "_" được tô son nghiêng
function ttl(sc,lab,txt,t,o){o=o||{};const y=o.y==null?250:o.y,size=o.size||84;
 const h=A(sc,`left:70px;top:${y}px;width:${o.w||940}px;z-index:6`);
 if(lab){const l=$(h,'',`font:600 25px Inter;letter-spacing:.34em;color:${SON};margin-bottom:16px`,lab);tl.fromTo(l,{opacity:0,x:-24},{opacity:1,x:0,duration:.6,ease:'power2.out'},t);}
 const ln=$(h,'pf glow',`font-size:${size}px;line-height:1.1;color:${INK};letter-spacing:-.005em`);
 const ws=txt.split(' ').map(w=>{const s=document.createElement('span');const it=w[0]=='_';s.className=it?'pfi':'';s.style.cssText='display:inline-block;margin-right:.24em;'+(it?'color:'+SON:'');s.textContent=it?w.slice(1):w;ln.appendChild(s);return s;});
 tl.fromTo(ws,{opacity:0,y:18,filter:'blur(10px)'},{opacity:1,y:0,filter:'blur(0px)',duration:.75,ease:'power2.out',stagger:.07},t+.15);
 sfx('whoosh',t,.22);return h;}
// line(sc, css, chữ, t, {size,it,col,align,z}) — một dòng serif hiện mờ -> rõ
function line(sc,css,txt,t,o){o=o||{};const e=A(sc,css+';z-index:'+(o.z||6),'');$(e,(o.it?'pfi':'pf')+' glow',`font-size:${o.size||52}px;line-height:1.2;color:${o.col||INK};text-align:${o.align||'left'}`,txt);
 tl.fromTo(e,{opacity:0,y:16,filter:'blur(9px)'},{opacity:1,y:0,filter:'blur(0px)',duration:.8,ease:'power2.out'},t);return e;}
// han(sc, css, chữ Hán, cỡ, màu, t, {op,s,d,vert,align,css,z}) — chữ Hán mực loang
function han(sc,css,ch,size,col,t,o){o=o||{};const w=A(sc,css+`;z-index:${o.z||4}`);
 $(w,'han',`font-size:${size}px;color:${col||INK};text-align:${o.align||'center'};filter:url(#inkf);${o.vert?'writing-mode:vertical-rl;letter-spacing:.08em;':''}${o.css||''}`,ch);
 tl.fromTo(w,{opacity:0,scale:o.s||1.1,filter:'blur(18px)'},{opacity:o.op==null?1:o.op,scale:1,filter:'blur(0px)',duration:o.d||1.2,ease:'power2.out'},t);return w;}
// hanCol(sc, x, y, [chữ], cỡ, [thời điểm], [màu]) — cột chữ dọc, từng chữ hiện theo lời đọc
function hanCol(sc,x,y,chs,size,times,cols){return chs.map((c,k)=>{sfx('tick',times[k],.2);return han(sc,`left:${x}px;top:${y+k*size*1.06}px;width:${size*1.1}px`,c,size,(cols&&cols[k])||INK,times[k],{d:.8});});}
// seal(sc, css, chữ, cỡ, t, góc) — triện son (1, 2 hoặc 4 chữ)
function seal(sc,css,txt,size,t,rot){const s=A(sc,css+`;width:${size}px;height:${size}px;background:${SON};border-radius:6px;display:flex;align-items:center;justify-content:center;z-index:7;filter:url(#inkr);box-shadow:inset 0 0 0 ${size*.05}px ${SON},inset 0 0 0 ${size*.075}px #f3dcc9`,`<div class="han" style="color:#f7ead8;font-size:${size*(txt.length>2?.36:txt.length>1?.42:.66)}px;line-height:1.08;text-align:center;${txt.length>2?'display:grid;grid-template-columns:1fr 1fr;':''}">${txt.length>2?txt.split('').map(c=>'<span>'+c+'</span>').join(''):txt}</div>`);
 tl.fromTo(s,{scale:1.7,opacity:0,rotation:(rot||-4)-10},{scale:1,opacity:.95,rotation:rot||-4,duration:.28,ease:'power4.in'},t);sfx('stamp',t+.25,.35);return s;}
// brush(sc, đường SVG, màu, độ dày, t, thời lượng, {z,op,sfx}) — nét cọ vẽ dần
function brush(sc,d,col,w,t,dur,o){o=o||{};const s=A(sc,`left:0;top:0;width:1080px;height:1920px;z-index:${o.z||3};pointer-events:none`,`<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="filter:url(#inkf);overflow:visible"><path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" opacity="${o.op||1}"/></svg>`);
 tl.to(s.querySelector('path'),{strokeDashoffset:0,duration:dur||.6,ease:'power2.inOut'},t);if(o.sfx!==false)sfx('whoosh',t,.2);return s;}
// enso(sc, tâm x, tâm y, bán kính, màu, độ dày, t, thời lượng, {z}) — vòng tròn thiền vẽ dần
function enso(sc,cx,cy,r,col,w,t,dur,o){o=o||{};const S=r*2+w*4;const e=A(sc,`left:${cx-S/2}px;top:${cy-S/2}px;width:${S}px;height:${S}px;z-index:${o.z||3}`,`<svg width="${S}" height="${S}" viewBox="0 0 ${S} ${S}" style="filter:url(#inkf);overflow:visible"><circle cx="${S/2}" cy="${S/2}" r="${r}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" transform="rotate(-80 ${S/2} ${S/2})"/><circle cx="${S/2}" cy="${S/2}" r="${r-w*.3}" fill="none" stroke="${col}" stroke-opacity=".3" stroke-width="${w*.35}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" transform="rotate(-62 ${S/2} ${S/2})"/></svg>`);
 const cs=e.querySelectorAll('circle');tl.to(cs[0],{strokeDashoffset:.06,duration:dur,ease:'power2.inOut'},t);tl.to(cs[1],{strokeDashoffset:.12,duration:dur*1.1,ease:'power2.inOut'},t+.12);sfx('whoosh',t,.22);return e;}
// paint(sc, tên ảnh trong images/ (không đuôi .jpg), [x,y,w,h], {w,x0,y0,x1,y1,s0,s1}, t0, d, {mask,op,fd,delay,origin,z})
// — tranh/ảnh chuyển động chậm (Ken Burns) trong khung viền mờ; trả {f,im}
const SOFT='radial-gradient(ellipse 70% 68% at 50% 50%,#000 58%,transparent 100%)';
function paint(sc,img,box,kb,t0,d,o){o=o||{};const m=o.mask===false?'':`-webkit-mask-image:${o.mask||SOFT};mask-image:${o.mask||SOFT};`;
 const f=A(sc,`left:${box[0]}px;top:${box[1]}px;width:${box[2]}px;height:${box[3]}px;overflow:hidden;z-index:${o.z||1};${m}`);
 const im=$(f,'',`position:absolute;left:0;top:0;width:${kb.w}px;transform-origin:${o.origin||'50% 50%'};filter:sepia(.28) saturate(.78) contrast(1.04)`,`<img src="images/${img}.jpg" style="width:100%;display:block">`);
 tl.fromTo(im,{x:kb.x0,y:kb.y0,scale:kb.s0||1},{x:kb.x1==null?kb.x0:kb.x1,y:kb.y1==null?kb.y0:kb.y1,scale:kb.s1||kb.s0||1,duration:d,ease:'none'},t0);
 tl.fromTo(f,{opacity:0},{opacity:o.op==null?1:o.op,duration:o.fd||1,ease:'power1.out'},t0+(o.delay||0));return {f,im};}
// mist(sc, y, t, thời lượng, độ đậm, hướng) — sương trôi ngang
function mist(sc,y,t,d,op,dir){const m=A(sc,`left:-320px;top:${y-120}px;width:1720px;height:520px;z-index:5;pointer-events:none;filter:blur(30px);background:radial-gradient(ellipse 45% 40% at 50% 50%,rgba(250,246,236,${(op||.8)*.75}),rgba(250,246,236,0) 75%)`);
 tl.fromTo(m,{x:(dir||1)*-220},{x:(dir||1)*220,duration:d,ease:'none'},t);tl.fromTo(m,{opacity:0},{opacity:1,duration:1.2},t);return m;}
// slip(sc, css, chữ, t, góc, cỡ) — mảnh giấy dán (nhãn)
function slip(sc,css,txt,t,rot,size){const s=A(sc,css+`;z-index:8;font-size:${size||40}px;transform:rotate(${rot||0}deg)`,txt,'slip');
 tl.fromTo(s,{opacity:0,y:-30,rotation:(rot||0)-12},{opacity:1,y:0,rotation:rot||0,duration:.5,ease:'back.out(1.6)'},t);sfx('pop',t+.05,.3);return s;}
// outroInk(sc, t0, d, {cta}) — cảnh kết theo theme (thay outro() mặc định)
function outroInk(sc,t0,d,o){o=o||{};
 enso(sc,540,560,190,INK,18,t0+.1,1.2);
 const av=A(sc,`left:410px;top:430px;width:260px;height:260px;border-radius:50%;overflow:hidden;border:6px solid ${SON};z-index:4`,'<img src="tiktok-avatar.jpg" style="width:100%;height:100%;object-fit:cover">');
 tl.fromTo(av,{scale:.6,opacity:0,filter:'blur(12px)'},{scale:1,opacity:1,filter:'blur(0px)',duration:.9,ease:'power2.out'},t0+.3);
 const nm=A(sc,'left:60px;top:800px;width:960px;text-align:center;z-index:5','');
 $(nm,'pf glow',`font-size:92px;line-height:1.05;color:${INK}`,o.name1||'Editor');$(nm,'pfi glow',`font-size:72px;line-height:1.1;color:${SON}`,o.name2||'Huy');
 tl.fromTo(nm,{opacity:0,y:20,filter:'blur(10px)'},{opacity:1,y:0,filter:'blur(0px)',duration:.9,ease:'power2.out'},t0+.8);
 if(o.cta){line(sc,'left:70px;top:1050px;width:940px',o.cta,t0+1.6,{it:true,size:54,align:'center'});brush(sc,'M300,1135 C450,1122 640,1145 780,1128',SON,7,t0+2,.6);}
 const fc=A(sc,'left:190px;top:1220px;width:700px;height:130px;display:flex;align-items:center;gap:24px;padding:0 28px;z-index:6','','slip');
 $(fc,'',`width:80px;height:80px;border-radius:50%;overflow:hidden;border:3px solid ${SON};flex:none`,'<img src="tiktok-avatar.jpg" style="width:100%;height:100%;object-fit:cover">');
 $(fc,'pf','flex:1;font-size:34px;white-space:nowrap',(o.name1||'Editor')+' '+(o.name2||'Huy'));
 const fb=$(fc,'',`position:relative;flex:none;width:230px;height:64px;border-radius:6px;background:${SON};color:#f7ead8;font:600 30px Inter;text-align:center;line-height:64px;white-space:nowrap;overflow:hidden`,'');
 const f1=$(fb,'a','left:0;right:0;top:0','Theo dõi'),f2=$(fb,'a','left:0;right:0;top:0;opacity:0','Đã theo dõi ✓');
 tl.fromTo(fc,{opacity:0,y:30},{opacity:1,y:0,duration:.6,ease:'power2.out'},t0+2.4);
 const tf=t0+3.6;tl.to(fb,{backgroundColor:INK,duration:.2},tf);tl.to(f1,{opacity:0,duration:.15},tf);tl.to(f2,{opacity:1,duration:.15},tf);sfx('click',tf,.4);
 seal(sc,'left:880px;top:1420px',o.seal||'道',110,t0+3,-6);}
