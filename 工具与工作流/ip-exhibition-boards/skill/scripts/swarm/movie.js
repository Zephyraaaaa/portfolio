// Coordinate system is the same as the editable Illustrator scene.
'use strict';
const C=document.querySelector('#screen'),ctx=C.getContext('2d',{willReadFrequently:true});
const PI=Math.PI, W=ART.width,H=ART.height, GAP=W*1.065,V=[98,130,1398,922],cx=797,cy=591;
const COLORS=['#077CFA','#F05223','#009A80','#8C4ADA','#EE286E','#F49513','#181924','#26B8D0'];
const rnd=i=>{let a=Math.sin(i*12.9781+8.39)*43758.544;return a-Math.floor(a)};
const mix=(a,b,p)=>a+(b-a)*p, limit=(v,a=0,b=1)=>Math.max(a,Math.min(v,b));
const seg=(a,b,t)=>limit((t-a)/(b-a)), smooth=v=>v*v*(3-2*v);
const ss=(a,b,t)=>smooth(seg(a,b,t)),ease=p=>1-(1-p)**3;
function layer(w,h){let e=document.createElement('canvas');e.width=Math.ceil(w);e.height=Math.ceil(h);return e}
function rect(c,x,y,w,h,r,color){c.fillStyle=color;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}
function line(c,x,y,a,b,color,w=1){c.strokeStyle=color;c.lineWidth=w;c.beginPath();c.moveTo(x,y);c.lineTo(a,b);c.stroke()}
const images={}, pieces=[], tabs=[], columns=[0,12.1,17.2,22.18];
let seq=0;
const papers=[], coverage=[];
const nav=layer(320*W/Math.max(W,H),320*H/Math.max(W,H)),ng=nav.getContext('2d');
function font(i){
 const f=i.font, spec=ART.fonts?.[f];
 const family=spec?.[0]||(f.includes('Arial')?'Arial':f.includes('Impact')?'Impact':'Microsoft YaHei');
 const weight=spec?.[1]||(/Bold/.test(f)?'700':'400');
 return weight+' '+i.size+'px '+JSON.stringify(family)
}
function paint(c,i) {
 const {type,x,y,w,h,points,fill,stroke,sw}=i;
 if(type==='image'){c.drawImage(images[i.file],x,y,w,h);return}
 if(type==='text'){c.fillStyle=fill;c.font=font(i);c.fillText(i.text,x,y);return}
 c.beginPath();
 if(type==='rect')c.roundRect(x,y,w,h,i.r||0);
 if(type==='ellipse')c.ellipse(x+w/2,y+h/2,w/2,h/2,0,0,2*PI);
 if(type==='poly'){for(const [a,b] of points)c.lineTo(a,b);if(i.closed)c.closePath()}
 if(fill&&fill!=='none'){c.fillStyle=fill;c.fill()}
 if(stroke&&stroke!=='none'&&sw>0){c.lineCap=c.lineJoin='round';c.strokeStyle=stroke;c.lineWidth=sw;c.stroke()}
}

// Render in the same layer order as the SVG. Timing is assigned separately,
// so moving a module earlier in the movie cannot reorder the finished artwork.
const fit=Math.min(1310/W,818/H), wide=Math.min(1330/(3*GAP+W),824/H);
const cameraKeys=[[0,0,W/2,H/2,fit],[1.44,0,W/2,H/2,fit],[2.71,0,W/2,H/2,fit*1.04]];
const startAt=[2.66,12.58,17.67,22.65],finishAt=[11.99,17.11,22.12,27.03];
function spriteFor(b,items){
 const first=items[0],id=seq++;
 let x=Infinity,y=Infinity,right=-Infinity,bottom=-Infinity,pad=W/420;
 function extend(a,k){x=Math.min(x,a);y=Math.min(y,k);right=Math.max(right,a);bottom=Math.max(bottom,k)}
 for(const i of items){
   if(i.stroke&&i.stroke!=='none')pad=Math.max(pad,i.sw*.6+1);
   if(i.type==='text'){
     ctx.font=font(i);
     let m=ctx.measureText(i.text);
     extend(i.x-m.actualBoundingBoxLeft,i.y-m.actualBoundingBoxAscent);
     extend(i.x+m.actualBoundingBoxRight,i.y+m.actualBoundingBoxDescent);
   }else if(i.points){for(const [a,k] of i.points)extend(a,k)}
   else{extend(i.x,i.y);extend(i.x+i.w,i.y+i.h)}
 }
 x-=pad;y-=pad;
 const w=right-x+pad,h=bottom-y+pad;
 const scale=Math.min(2440/W,2700/w,2700/h,Math.sqrt(1950000/(w*h)));
 const sprite=layer(w*scale,h*scale),g=sprite.getContext('2d');
 g.scale(sprite.width/w,sprite.height/h);g.translate(-x,-y);
 for(const i of items)paint(g,i);
 let col=items.find(i=>i.fill&&i.fill!=='none')?.fill||COLORS[id%4];
 const name=first.type==='text'?first.text:first.group||first.name;
 const o={b,id,x,y,w,h,sprite,name,col,count:items.length,layer:ART.layers.indexOf(first.layer),
   mx:limit((x+w/2)/W),my:limit((y+h/2)/H),kind:first.type,importance:1};
 if(first.type==='image'){
   o.mode=w>W*.3?'place':'drop';o.label=o.mode==='place'?'置入':'配图';o.importance=4
 }else if(first.type==='text'){
   o.mode='type';o.label=first.size>W*.028?'标题':'文字';
   ctx.font=font(first);
   const chars=Array.from(first.text);let prefix='';
   o.steps=chars.map(ch=>{prefix+=ch;return limit((ctx.measureText(prefix).width+first.x-x)/w)});
   o.steps[o.steps.length-1]=1;
   o.importance=first.size>W*.035?3:1;
 }else if(o.layer===4||items.length>=6&&h>H*.03){
   o.mode=o.layer===4?'drop':'pop';
   o.label=o.layer===4?'造型':'图形';o.importance=3
 }else if(w/h>5||h/w>5){
   o.mode='wipe';o.label='对齐'
 }else{
   o.mode='box';o.label=o.layer<2?'色块':'描边'
 }
 return o
}

function splitBoard(b,board){
 const groups=[];
 let batch=[];
 function emit(){
   if(batch.length)groups.push(spriteFor(b,batch));
   batch=[]
 }
 let count=0;papers[b]='#ffffff';
 for(const key of ART.layers){
   for(const item of board.items){
     if(item.layer!==key)continue;
     if(!count++&&item.type==='rect'&&item.x===0&&item.y===0&&item.w===W&&item.h===H&&
        !item.r&&item.fill!=='none'&&(!item.stroke||item.stroke==='none')){
       papers[b]=item.fill;continue
     }
     const single=item.type==='image'||item.type==='text';
     const prev=batch.at(-1);
     // Split distant rules and colour swatches, keeping character paths together.
     const distant=prev&&item.type==='rect'&&prev.type==='rect'&&
       (Math.abs(item.y-prev.y)>.24*H||Math.abs(item.x-prev.x)>.105*W&&ART.layers.indexOf(key)===1);
     if(single||prev&&(item.group!==prev.group||distant))emit();
     batch.push(item);
     if(single)emit();
   }
   emit()
 }
 if(count!==board.items.length||!groups.length)throw Error('Invalid or empty board layers: '+board.name);
 return groups
}

// Find the natural horizontal breaks in each project. A full-width photograph
// is given enough vertical room to show both edges while its handles are active.
function sections(b,groups){
 const photos=groups.filter(p=>p.mode==='place'&&p.w>W*.6&&p.h>H*.22).sort((a,b)=>a.y-b.y);
 let stops=[[.405,.675],[.461,.718],[.30,.54,.74],[.397,.646]][b];
 if(photos.length===1&&photos[0].my<.52){
   let edge=limit((photos[0].y+photos[0].h)/H+.024,.36,.67);
   stops=[edge,edge+(1-edge)*.49]
 }else if(photos.length>=2){
   stops=[limit((photos[0].my+photos[1].my)/2,.36,.64)];
 }
 const spans=[];let top=0;
 for(const end of [...stops,1]){
   const rows=groups.filter(o=>o.my>=top&&(o.my<end||end===1));
   if(rows.length)spans.push({top,end,rows});
   top=end
 }
 return spans
}
function arrange(b,board){
 const groups=splitBoard(b,board);
 pieces.push(...groups);
 let bands=sections(b,groups);
 const begin=startAt[b],finish=finishAt[b];
 const scores=bands.map(({top,end,rows},j)=>Math.sqrt(end-top)*Math.pow(rows.length,.17)*(j===0&&b===0?1.6:1));
 const score=scores.reduce((v,w)=>v+w,0);
 let from=begin;
 const tasks=[];
 for(let n=0;n<bands.length;n++){
   const {top,end,rows}=bands[n],span=(finish-begin)*scores[n]/score,until=from+span;
   const zoom=Math.min(1344/W,858/(H*(end-top)));
   const y=limit((top+end)*H/2,Math.min(H/2,426/zoom),Math.max(H/2,H-426/zoom));
   let ramp=Math.min(span*.31,n===0?(b===0?.91:.49):.35);
   cameraKeys.push([from+ramp,b,W/2,y,zoom],[until-Math.min(.19,span*.14),b,W/2,y,zoom*1.018]);
   // Keep repeated cards in neat left-to-right passes with a short stagger.
   const line=Math.max(.075,(end-top)/3);
   const order=o=>{
     let py=(o.my-top)/line;
     if(o.mode==='place')py=Math.max(.12,(o.y/H-top)/line);
     const row=Math.floor(py+.12);
     return row+o.mx*.55+(py-row)*.27+o.layer*.037;
   };
   rows.sort((a,b)=>order(a)-order(b)||a.id-b.id);
   const pause=b===0&&n===0?0:Math.min(span*.25,.26);
   const length=span-pause;
   const priority=o=>o.mode==='place'?0:o.mode==='type'?3:o.mode==='drop'?2:1;
   for(const [j,o] of rows.entries()){
     const pace=j/Math.max(1,rows.length-1);
     const duration=o.mode==='place'?(b===0?1.03:.69):o.mode==='type'?(o.importance===3?.53:.25):o.mode==='drop'?.4:.32;
     o.dur=Math.min(duration,length*.76);
     const elapsed=pace*Math.max(0,length-Math.min(length*.58,.38));
     o.time=from+pause+Math.min(elapsed,length-o.dur);
     o.end=o.time+o.dur;
     if(o.mode==='place'||(o.kind==='text'&&o.importance>1&&o.my<.25&&b===0)){
       o.time=from+pause+Math.min(length-o.dur,.51+o.my*.89+(o.mode==='place'?0:pace*1.5));
       o.end=o.time+o.dur
     }
   }
   const ranked=rows.slice().sort((a,b)=>b.importance-a.importance||a.time-b.time);
   for(const o of ranked){
     // Give busy sections fewer selection handles. A pointer assigned to a
     // longer drag remains attached until the placement is complete.
     const first=priority(o),candidates=[first,...[0,1,2,3].filter(v=>v!==first)];
     const agent=candidates.find(i=>!tasks.some(q=>q.agent===i&&q.time<o.end+.04&&q.end>o.time-.04));
     if(agent===undefined)continue;
     o.agent=agent;tabs.push(o);tasks.push(o)
   }
   from=until
 }
 const count=groups.reduce((sum,o)=>sum+o.count,0);
 const backgrounds=board.items.length-count;
 if(backgrounds<0||backgrounds>1)throw Error('Incomplete layers for '+board.name);
 if(groups.some(o=>!Number.isFinite(o.end)||o.end>finish+.001))throw Error('Bad timeline for '+board.name);
 coverage.push({name:board.name,items:board.items.length,pieces:groups.length,objects:count,backgrounds,
   paper:papers[b],start:begin,end:finish,tasks:tasks.length});
 cameraKeys.push([finish+(b===3?.56:.35),b,W/2,H/2,fit]);
 if(b===3)cameraKeys.push([28.55,1.5,W/2,H/2,wide*.975],[30,1.5,W/2,H/2,wide])
}
function camera(t){
 const n=cameraKeys.findIndex(a=>a[0]>t);
 const a=n<0?cameraKeys.at(-1):cameraKeys[n-1],b=n<0?a:cameraKeys[n];
 const u=a===b?0:ss(a[0],b[0],t);
 const x=mix(a[1]*GAP+a[2],b[1]*GAP+b[2],u),y=mix(a[3],b[3],u),z=Math.exp(mix(Math.log(a[4]),Math.log(b[4]),u));
 return {x,y,z,ox:cx-x*z,oy:cy-y*z,X(x){return this.ox+z*x},Y(y){return this.oy+z*y}}
}
function geo(o,t) {
 let l=seg(o.time,o.end,t),k=smooth(l),s=1,rx=1,ry=1,dx=0,dy=0;
 if(o.mode==='drop'||o.mode==='pop'){
   const q=l-1, v=1+2.45*q*q*q+1.45*q*q;
   s=mix(o.mode==='pop'?.28:.67,1,v);
   if(o.mode==='drop'){dx=(rnd(o.id+32)-.5)*W*.156*(1-ease(l));dy=(rnd(o.id+151)>.5?.075:-.075)*W*(1-ease(l))}
 }
 if(o.mode==='place'){s=.18+.82*k;dx=-o.w*(1-s)*.5;dy=-o.h*(1-s)*.5}
 if(o.mode==='box'){rx=k;ry=k}
 if(o.mode==='type'||o.mode==='wipe'||o.mode==='swatch')rx=o.steps?(l>0?o.steps[Math.ceil(l*o.steps.length)-1]:0):k;
 let x=o.x+o.w*(1-s)*.5+dx,y=o.y+o.h*(1-s)*.5+dy,w=s*o.w,h=s*o.h;
 return {x,y,w,h,rx,ry,l}
}
function pin(o,t){
 const {x,y,w,h,rx,ry}=geo(o,t);
 if(o.mode==='type')return [x+w*rx,y+h*.68];
 if(o.mode==='wipe')return [x+w*rx,y+h*.78];
 if(o.mode==='place'||o.mode==='box')return [x+w*rx,y+h*ry];
 return [x+w*.79,y+h*.76]
}
function boxAt(o,t,c){
 const p=geo(o,t);
 return [c.X(o.b*GAP+p.x),c.Y(p.y),p.w*p.rx*c.z,p.h*p.ry*c.z]
}
