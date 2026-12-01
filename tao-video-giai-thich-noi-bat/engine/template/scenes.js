// Mỗi cảnh: B_['id']=(sc,t0,d,i)=>{...}  — sc: lớp chứa cảnh (1080×1920), t0: giây bắt đầu, d: thời lượng, i: chỉ số cảnh.
// Có sẵn: head, pop, slide, type, count, check, burst, cursor, moveTo, ripple, frame, ring, stamp, outro, A, $, T, sfx, tl.
// Màu: O cam, B xanh, R đỏ, K đen, G lục, Y vàng. Vùng an toàn: y 230–1590 (trên là logo, dưới là phụ đề).
B_['hook']=(sc,t0,d,i)=>{
 head(sc,'DÒNG ĐEN','DÒNG MÀU',B,t0+.1);
 const n=A(sc,'left:0;width:1080px;top:700px;text-align:center;font:900 200px/1 Inter;letter-spacing:-.07em');
 count(n,100,t0+.8,1.6,v=>Math.round(v)+'%',true);pop(n,t0+.8,{s:.6,d:.4});
 burst(sc,540,900,t0+2.4,18,[O,B,K],260);
};
B_['point1']=(sc,t0,d,i)=>{
 head(sc,'Ý CHÍNH','THỨ NHẤT',O,t0+.1);
 [['01','Bước một',O],['02','Bước hai',B],['03','Bước ba',G]].forEach(([nb,tx,col],k)=>{const y=620+k*150,tt=t0+.8+k*.5;
  const r=A(sc,`left:90px;top:${y}px;width:900px;height:120px;padding:0 34px;display:flex;align-items:center;gap:28px`,`<b style="font:900 38px Inter;color:${col}">${nb}</b><span style="font:900 40px Inter">${tx}</span>`,'card');
  slide(r,tt,-300,0);check(r,'right:34px;top:34px',50,G,tt+.5);sfx('tick',tt+.55,.9);});
};
B_['outro']=(sc,t0,d,i)=>outro(sc,t0,d,{cta:'Xem thêm video mới'});
