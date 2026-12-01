// Nhạc nền + SFX tự tạo bằng code, khớp mốc thời gian chuyển động (dist/sfx.json), trộn với giọng đọc.
// Dùng: node engine/audio.cjs videos/<slug>
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const root=path.resolve(process.argv[2]||'.'),dir=path.join(root,'dist'),SR=44100;
const PL=JSON.parse(fs.readFileSync(path.join(root,'assets/scene-plan.json'),'utf8'));
const sfxEv=JSON.parse(fs.readFileSync(path.join(dir,'sfx.json'),'utf8'));
const SCRIPT=JSON.parse(fs.readFileSync(path.join(root,'script.json'),'utf8'));
const DUR=+(PL[PL.length-1].start+PL[PL.length-1].duration).toFixed(2),N=Math.ceil(DUR*SR);
let seed=1234;const rnd=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const TAU=Math.PI*2;
function wav(file,L,R){const n=L.length,b=Buffer.alloc(44+n*4);b.write('RIFF',0);b.writeUInt32LE(36+n*4,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(2,22);b.writeUInt32LE(SR,24);b.writeUInt32LE(SR*4,28);b.writeUInt16LE(4,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(n*4,40);
 for(let i=0;i<n;i++){b.writeInt16LE(Math.max(-32767,Math.min(32767,Math.round(L[i]*32767))),44+i*4);b.writeInt16LE(Math.max(-32767,Math.min(32767,Math.round(R[i]*32767))),46+i*4);}fs.writeFileSync(file,b);}

// ---------- MUSIC ----------
const BPM=(SCRIPT.music&&SCRIPT.music.bpm)||126,beat=60/BPM,bar=beat*4;
const mL=new Float32Array(N),mR=new Float32Array(N);
const add=(buf,t,arr,g)=>{const s=Math.floor(t*SR);for(let i=0;i<arr.length&&s+i<N;i++)if(s+i>=0)buf[s+i]+=arr[i]*g;};
const hz=m=>440*Math.pow(2,(m-69)/12);
const kickT=[];
function kick(){const n=Math.floor(.4*SR),a=new Float32Array(n);let ph=0;for(let i=0;i<n;i++){const t=i/SR,f=48+110*Math.exp(-t*34);ph+=TAU*f/SR;a[i]=Math.sin(ph)*Math.exp(-t*7)*1.0+(i<80?(rnd()-.5)*.5:0);}return a;}
function clap(){const n=Math.floor(.22*SR),a=new Float32Array(n);let lp=0;for(let i=0;i<n;i++){const t=i/SR;const x=rnd()*2-1;lp+=.5*(x-lp);const hp=x-lp;const env=Math.exp(-t*28)*(1+.8*(t%.012<.004?1:0));a[i]=hp*env*.6;}return a;}
function hat(open){const n=Math.floor((open?.18:.05)*SR),a=new Float32Array(n);let lp=0;for(let i=0;i<n;i++){const t=i/SR,x=rnd()*2-1;lp+=.7*(x-lp);a[i]=(x-lp)*Math.exp(-t*(open?18:90))*.5;}return a;}
function bass(f,len){const n=Math.floor(len*SR),a=new Float32Array(n);let ph=0,lp=0;for(let i=0;i<n;i++){const t=i/SR;ph+=f/SR;const saw=2*(ph%1)-1;const sq=Math.sin(TAU*ph);const cut=.04+.22*Math.exp(-t*14);lp+=cut*(saw-lp);const env=Math.min(1,t*200)*Math.exp(-t*3.2);a[i]=(lp*.8+sq*.5)*env;}return a;}
function pluck(f,len){const n=Math.floor(len*SR),a=new Float32Array(n);let ph=0,lp=0;for(let i=0;i<n;i++){const t=i/SR;ph+=f/SR;const saw=2*(ph%1)-1;const tri=Math.abs(4*((ph+.25)%1)-2)-1;const cut=.05+.35*Math.exp(-t*18);lp+=cut*((saw+tri)*.5-lp);a[i]=lp*Math.exp(-t*11)*Math.min(1,t*400);}return a;}
function pad(f,len){const n=Math.floor(len*SR),a=new Float32Array(n);for(let i=0;i<n;i++){const t=i/SR;const env=Math.min(1,t*2)*Math.min(1,(len-t)*3);a[i]=(Math.sin(TAU*f*t)+.5*Math.sin(TAU*f*1.005*t)+.3*Math.sin(TAU*f*2*t))*env*.12;}return a;}
const PROGS={ // [hợp âm x4], [nốt gốc bass x4]
 'am-f-c-g':[[[57,60,64],[53,57,60],[48,52,55],[55,59,62]],[45,41,36,43]],   // sáng, năng động (mặc định)
 'c-g-am-f':[[[48,52,55],[55,59,62],[57,60,64],[53,57,60]],[36,43,45,41]],   // vui, tích cực
 'dm-bb-f-c':[[[50,53,57],[58,62,65],[53,57,60],[48,52,55]],[38,34,41,36]],  // nghiêm túc, công nghệ
};
const PR=PROGS[(SCRIPT.music&&SCRIPT.music.progression)||'am-f-c-g']||PROGS['am-f-c-g'];
const prog=PR[0],roots=PR[1];
const K=kick(),C=clap(),H=hat(false),HO=hat(true);
const totalBars=Math.ceil(DUR/bar);
const arpPat=[0,1,2,1,2,1,0,2,0,1,2,1,2,3,2,1];
for(let b=0;b<totalBars;b++){
 const t0=b*bar,ch=prog[b%4],rt=roots[b%4];
 const sec=b<2?0:b<Math.max(4,Math.round(totalBars*.14))?1:b<Math.round(totalBars*.29)?2:3; // 0 intro,1 groove,2 full,3 hold (tỉ lệ theo độ dài)
 if(sec>=1)for(let k=0;k<4;k++){add(mL,t0+k*beat,K,.95);add(mR,t0+k*beat,K,.95);kickT.push(t0+k*beat);}
 if(sec>=2)for(let k=1;k<4;k+=2){add(mL,t0+k*beat,C,.5);add(mR,t0+k*beat,C,.5);}
 if(sec>=1)for(let k=0;k<8;k++){const t=t0+k*beat/2+(k%2?0:0);if(k%2)add(mL,t,k%4===3?HO:H,.45),add(mR,t,k%4===3?HO:H,.4);else if(sec>=2){add(mL,t,H,.18);add(mR,t,H,.2);}}
 if(sec>=1)for(let k=0;k<8;k++){if(k%2===0||k===7){const f=hz(rt+(k===7?12:0));const a=bass(f,beat/2*.95);add(mL,t0+k*beat/2,a,.55);add(mR,t0+k*beat/2,a,.55);}}
 for(let k=0;k<16;k++){const nt=ch[arpPat[k]%3]+(arpPat[k]===3?12:0)+(sec>=2&&k%4===0?12:0);const a=pluck(hz(nt+12),beat/4*1.8);const t=t0+k*beat/4;
  const g=sec===0?.32:.26;add(mL,t,a,g*(k%2?.7:1));add(mR,t+.004,a,g*(k%2?1:.7));
  add(mL,t+beat*.75,a,g*.28);add(mR,t+beat*.75*1.02,a,g*.28);} // echo
 if(sec>=2){ch.forEach(n=>{const a=pad(hz(n),bar);add(mL,t0,a,.55);add(mR,t0,a,.55);});}
}
// sidechain pump on non-kick parts (simple): attenuate music around kicks where already mixed except kick itself -> apply light global pump
const pump=new Float32Array(N).fill(1);kickT.forEach(t=>{const s=Math.floor(t*SR);for(let i=0;i<Math.floor(.22*SR)&&s+i<N;i++){const g=1-.35*Math.exp(-i/SR*14);pump[s+i]=Math.min(pump[s+i],g);}});
// fade in / out
for(let i=0;i<N;i++){const t=i/SR;const f=Math.min(1,t/.8)*Math.min(1,(DUR-t)/2.2);mL[i]*=f*(.6+.4*pump[i]);mR[i]*=f*(.6+.4*pump[i]);}
wav(path.join(dir,'music.wav'),mL,mR);

// ---------- SFX ----------
function noiseSweep(len,c0,c1,peak,band){const n=Math.floor(len*SR),a=new Float32Array(n);let y=0,y2=0;for(let i=0;i<n;i++){const t=i/n;const c=c0+(c1-c0)*Math.sin(Math.PI*Math.min(1,t*(band||1)));const x=rnd()*2-1;y+=c*(x-y);y2+=c*(y-y2);const env=Math.pow(Math.sin(Math.PI*Math.min(1,t)),peak||1.4);a[i]=(y-y2)*env*5;}return a;}
const S={
 whoosh:(len)=>{const n=Math.floor(len*SR),a=new Float32Array(n);let y=0,y2=0,y3=0;for(let i=0;i<n;i++){const t=i/n;const c=.015+.07*Math.sin(Math.PI*Math.pow(t,.7));const x=rnd()*2-1;y+=c*(x-y);y2+=c*(y-y2);y3+=c*(y2-y3);const env=Math.pow(Math.sin(Math.PI*Math.pow(t,.6)),2);a[i]=y3*env*9;}return a;},
 riser:(len)=>{const n=Math.floor(len*SR),a=new Float32Array(n);let y=0;for(let i=0;i<n;i++){const t=i/n;y+=(.01+.45*t*t)*((rnd()*2-1)-y);a[i]=y*t*t*1.6*Math.min(1,(n-i)/(SR*.05));}return a;},
 hit:()=>{const n=Math.floor(.4*SR),a=new Float32Array(n);let ph=0;for(let i=0;i<n;i++){const t=i/SR;ph+=TAU*(40+80*Math.exp(-t*30))/SR;a[i]=Math.sin(ph)*Math.exp(-t*9)+(i<120?(rnd()-.5)*.8:0);}return a;},
 tick:()=>{const n=Math.floor(.05*SR),a=new Float32Array(n);for(let i=0;i<n;i++){const t=i/SR;a[i]=Math.sin(TAU*2400*t)*Math.exp(-t*90)*.6+Math.sin(TAU*4800*t)*Math.exp(-t*140)*.2;}return a;},
 key:()=>{const n=Math.floor(.035*SR),a=new Float32Array(n);let lp=0;for(let i=0;i<n;i++){const t=i/SR,x=rnd()*2-1;lp+=.35*(x-lp);a[i]=(x-lp)*Math.exp(-t*160)*.7+Math.sin(TAU*900*t)*Math.exp(-t*200)*.3;}return a;},
 pop:()=>{const n=Math.floor(.18*SR),a=new Float32Array(n);let ph=0;for(let i=0;i<n;i++){const t=i/SR;ph+=TAU*(250+800*Math.min(1,t*14))/SR;a[i]=Math.sin(ph)*Math.exp(-t*24)*.9;}return a;},
 click:()=>{const n=Math.floor(.06*SR),a=new Float32Array(n);for(let i=0;i<n;i++){const t=i/SR;a[i]=(Math.sin(TAU*1300*t)*Math.exp(-t*120)+(i<40?(rnd()-.5):0))*.8;}return a;},
 stamp:()=>{const n=Math.floor(.5*SR),a=new Float32Array(n);let ph=0,lp=0;for(let i=0;i<n;i++){const t=i/SR;ph+=TAU*(60+120*Math.exp(-t*40))/SR;const x=rnd()*2-1;lp+=.25*(x-lp);a[i]=Math.sin(ph)*Math.exp(-t*8)*1.1+(x-lp)*Math.exp(-t*60)*.7;}return a;},
 chime:()=>{const n=Math.floor(.9*SR),a=new Float32Array(n);const notes=[[880,0],[1318.5,.09],[1760,.18]];for(let i=0;i<n;i++){const t=i/SR;let v=0;notes.forEach(([f,d])=>{const tt=t-d;if(tt>0)v+=Math.sin(TAU*f*tt)*Math.exp(-tt*6)*.4+Math.sin(TAU*f*2*tt)*Math.exp(-tt*9)*.1;});a[i]=v;}return a;},
 buzz:()=>{const n=Math.floor(.4*SR),a=new Float32Array(n);let ph=0,lp=0;for(let i=0;i<n;i++){const t=i/SR;ph+=(110-30*t)/SR;const sq=ph%1<.5?1:-1;lp+=.12*(sq-lp);a[i]=lp*Math.exp(-t*5)*1.2;}return a;},
 sparkle:()=>{const n=Math.floor(.7*SR),a=new Float32Array(n);for(let k=0;k<9;k++){const f=2800+rnd()*3200,d=rnd()*.25,s=Math.floor(d*SR);for(let i=0;s+i<n&&i<SR*.15;i++){const t=i/SR;a[s+i]+=Math.sin(TAU*f*t)*Math.exp(-t*30)*.25;}}return a;},
};
const sL=new Float32Array(N),sR=new Float32Array(N);const cache={};
sfxEv.forEach(e=>{const key=e.n==='riser'?'riser'+e.t:e.n;if(!S[e.n])return;const isTr=e.n==='whoosh'&&PL.some(p=>Math.abs(e.t-(p.start-.17))<.03);const kk=e.n==='whoosh'?(isTr?'wT':'wE'):key;const a=e.n==='riser'?S.riser(e.t<1?1.1:1.3):(cache[kk]||(cache[kk]=e.n==='whoosh'?S.whoosh(isTr?.3:.2):S[e.n]()));
 const pan=((Math.round(e.t*100)%7)-3)/30;const g={whoosh:isTr?.2:.07,riser:.5,hit:.8,tick:.4,key:.45,pop:.6,click:.7,stamp:.85,chime:.5,buzz:.5,sparkle:.55}[e.n]*e.v;
 const t=e.n==='riser'?Math.max(0,e.t):e.t;add(sL,t,a,g*(1-pan));add(sR,t,a,g*(1+pan));});
wav(path.join(dir,'sfx.wav'),sL,sR);

// ---------- MIX ----------
// Âm lượng mục tiêu theo nơi đăng: script.json "loudness": {"I":-14,"TP":-1.5} (mặc định -14 LUFS, chuẩn TikTok/Reels/YouTube).
// Hai lượt: trộn thô -> đo -> loudnorm tuyến tính theo số đo (chính xác hơn một lượt).
const LN=Object.assign({I:-14,TP:-1.5,LRA:11},SCRIPT.loudness||{});
const raw=path.join(dir,'audio-raw.wav'),out=path.join(dir,'audio-mix.mp3');
const f='[1:a]asplit=2[vo][vk];[0:a][vk]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350:makeup=1[md];[md]volume=0.42[md2];[2:a]volume=1.0[sf];[vo]volume=1.15[vo2];[vo2][md2][sf]amix=inputs=3:normalize=0:duration=longest,atrim=0:'+DUR+'[o]';
execFileSync('ffmpeg',['-v','error','-y','-i',path.join(dir,'music.wav'),'-i',path.join(root,'assets/voice.mp3'),'-i',path.join(dir,'sfx.wav'),'-filter_complex',f,'-map','[o]','-ar','44100',raw]);
const ln=`loudnorm=I=${LN.I}:TP=${LN.TP}:LRA=${LN.LRA}`;
const meas=r=>{const s=require('child_process').spawnSync('ffmpeg',['-hide_banner','-i',r,'-af',ln+':print_format=json','-f','null','-'],{encoding:'utf8'}).stderr;return JSON.parse(s.slice(s.lastIndexOf('{'),s.lastIndexOf('}')+1));};
// lượt 2: tăng/giảm đúng phần lệch (giữ nguyên động lực), rồi giới hạn đỉnh có chừa 0.7 dB cho phần nhô khi nén MP3; lặp tối đa 3 lần cho sát mục tiêu
const m=meas(raw);let gain=LN.I-(+m.input_i),r2;
for(let k=0;k<3;k++){
 const lim=Math.pow(10,(LN.TP-.7)/20).toFixed(4);
 execFileSync('ffmpeg',['-v','error','-y','-i',raw,'-af',`volume=${gain.toFixed(2)}dB,aresample=176400,alimiter=limit=${lim}:level=false:attack=3:release=60,aresample=44100`,'-ar','44100','-b:a','192k',out]);
 r2=meas(out);const err=LN.I-(+r2.input_i);if(Math.abs(err)<=.3)break;gain+=err;}
fs.unlinkSync(raw);
console.log(`mix done · âm lượng ${(+r2.input_i).toFixed(1)} LUFS (mục tiêu ${LN.I}), đỉnh ${(+r2.input_tp).toFixed(1)} dBTP (giới hạn ${LN.TP})`);
if(Math.abs(r2.input_i-LN.I)>1)console.log('  CẢNH BÁO: lệch mục tiêu >1 LU (thường do đỉnh bị giới hạn); nghe thử và cân lại nhạc/SFX nếu cần');
