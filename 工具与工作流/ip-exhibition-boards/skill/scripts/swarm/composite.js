function sheet(g,b,t,navOnly=false){
 g.save();g.beginPath();g.rect(0,0,W,H);g.clip();
 g.fillStyle='#fff';g.fillRect(0,0,W,H);
 const fill=b===0?ss(1.47,2.62,t):ss(columns[b],columns[b]+.31,t);
 g.fillStyle=papers[b];g.fillRect(0,0,W,H*fill);
 for(const o of pieces){
   if(o.b!==b||o.time>=t)continue;
   if(t>=o.end||navOnly){g.drawImage(o.sprite,o.x,o.y,o.w,o.h);continue}
   const p=geo(o,t);
   if(p.rx<=0||p.ry<=0)continue;
   g.save();
   if(o.mode==='drop'||o.mode==='place'||o.mode==='pop')g.globalAlpha=ss(0,.22,p.l);
   if(p.rx<1||p.ry<1){g.beginPath();g.rect(p.x,p.y,p.w*p.rx,p.h*p.ry);g.clip()}
   g.drawImage(o.sprite,p.x,p.y,p.w,p.h);
   g.restore()
 }
 g.restore()
}
function layout(g,t,cam){
 g.save();g.beginPath();g.rect(...V);g.clip();
 g.fillStyle='#343434';g.fillRect(...V);
 g.save();g.translate(cam.ox,cam.oy);g.scale(cam.z,cam.z);
 for(let b=0;b<4;b++){
  if(t<columns[b]||cam.X(b*GAP)>1500||cam.X(b*GAP+W)<98)continue;
  g.save();g.translate(b*GAP,0);
  g.shadowColor='#0009';g.shadowBlur=12;g.shadowOffsetX=2;g.shadowOffsetY=4;
  g.fillStyle='#171719';g.fillRect(-W*.001,-W*.001,W*1.002,H+W*.002);g.shadowColor='transparent';g.shadowBlur=0;
  sheet(g,b,t);g.restore()
 }
 g.restore();
 const selected=guides(g,t,cam);
 g.restore();
 const cur=limit(Math.round((cam.x-W/2)/GAP),0,3);
 ng.save();ng.scale(nav.width/W,nav.height/H);sheet(ng,cur,t,true);ng.restore();
 let built=pieces.filter(o=>o.time<t).sort((a,b)=>b.time-a.time);
 const active=new Map();
 for(const o of built)if(!active.has(o.layer)){
   const name=ART.layers[o.layer].replace(/^\d+\s+/, '');
   active.set(o.layer,{name:name+' / '+o.name,color:COLORS[o.layer%8],thumb:o.sprite})
 }
 if(!active.has(0))active.set(0,{name:t<1.47?'图层 1':ART.layers[0],color:'#7cb2fc',thumb:null});
 const stack=[...active.values()];
 let tool=selected?.mode==='type'?'文字':selected?.mode==='box'||(t>=1.45&&t<2.7)?'矩形':selected?.mode==='place'?'直接选择':'选择';
 let view=[((98-cam.ox)/cam.z-cur*GAP)/W,(130-cam.oy)/cam.z/H,V[2]/cam.z/W,V[3]/cam.z/H];
 let selectedColor=selected?.col||built[0]?.col||(t>1.47?papers[cur]:'#FFFFFF');
 window.drawEditor(g,{t,tool,color:selectedColor,zoom:cam.z*46.32/ART.scale,
  view,layers:stack,nav,doc:ART.title+'.ai'+(t>1.47&&t<28.45?'*':''),status:t>27.98&&t<28.66?'正在保存':''})
}
window.draw=function(t,alpha=false){
 t=limit(t,0,29.999);
 let cam=camera(t);
 ctx.clearRect(0,0,C.width,C.height);
 if(!alpha)layout(ctx,t,cam);
 ctx.save();ctx.beginPath();ctx.rect(...V);ctx.clip();pointers(ctx,t,cam);ctx.restore();
 return C
};
window.ready=(async()=>{
 await document.fonts.ready;
 await Promise.all(Object.entries(RASTERS).map(async([f,url])=>{let i=new Image();i.src=url;await i.decode();images[f]=i}));
 ART.boards.forEach((board,b)=>arrange(b,board));
 tabs.sort((a,b)=>a.time-b.time);
 tabs.forEach(o=>team[o.agent].push(o));
 return {pieces:pieces.length,leads:team.map(k=>k.length),boards:coverage}
})();
