// ---------- build scenes + transitions ----------
const wipes=document.getElementById('wipes');const wcol=[O,K,B];const wd=[...wipes.children];gsap.set(wd,{xPercent:-101});
PLAN.forEach((p,i)=>{
 const sc=document.createElement('div');sc.className='scene clip';sc.id='scene-'+p.id;sc.dataset.start=p.start;sc.dataset.duration=p.duration;sc.dataset.trackIndex=1;stage.insertBefore(sc,document.getElementById('wipes'));
 const cam=$(sc,'cam','');
 tl.set(sc,{opacity:1},p.start);tl.set(sc,{opacity:0},p.start+p.duration);
 tl.fromTo(cam,{scale:1,transformOrigin:'50% 50%'},{scale:1.035,duration:p.duration,ease:'none'},p.start);
 if(!B_[p.id])throw new Error('Thiếu hoạt cảnh B_["'+p.id+'"] trong scenes.js');
 B_[p.id](cam,p.start,p.duration,i);
 if(i>0){const w=wd[i%3];const b=p.start;w.style.background=wcol[i%3];
  tl.fromTo(w,{xPercent:-101},{xPercent:0,duration:.16,ease:'power3.in'},b-.16);tl.to(w,{xPercent:101,duration:.22,ease:'power3.out'},b+.01);sfx('whoosh',b-.17,.8);}
});
sfx('riser',0,.5);
})();
