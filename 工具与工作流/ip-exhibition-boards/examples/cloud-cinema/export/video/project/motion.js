// Task choreography, transform controls and independent pointer paths.
const team=Array.from({length:4},()=>[]), labels=['置入','图形','对齐','文字'];
const defs=[
  [1.54, 1034,250, '画板', 1102,969],[1.47,511,207,'背景',512,942],
  [1.55,523,752,'分栏',773,752],[1.66,967,321,'标尺',1040,387]
];

function origin(t){
 let p=ss(.18,.89,t);return [mix(578,988,p),mix(330,711,p)-32*Math.sin(p*PI)]
}
function lead(i,t,c){
 let [at,x,y,txt,fx,fy]=defs[i];
 let l=ss(at,2.62,t);
 if(i===1){x=c.X(.01*W);fy=c.Y(H);y=c.Y(0)}
 if(i===0){x=c.X(.97*W);fx=c.X(.97*W);y=c.Y(.01*H);fy=c.Y(H)}
 let pt=[mix(x,fx,l),mix(y,fy,l)];
 if(i===1&&t>2.62){let u=ss(2.62,3.48,t);pt=[mix(pt[0],575+88*Math.sin(t*3),u),mix(pt[1],716+68*Math.cos(t*3),u)]}
 let list=team[i];
 for(let j=0;j<list.length;j++){
   let o=list[j];if(o.time>t+.58)break;
   const prev=list[j-1];
   let last=prev?Math.min(prev.end,o.time):2.36;
   const head=Math.max(last,o.time-.38);
   if(t<head)break;
   const end=Math.min(o.end,list[j+1]?.time||40);
   let tt=limit(t,o.time,end);
   let [tx,ty]=pin(o,tt);
   let x=c.X(o.b*GAP+tx),y=c.Y(ty);
   if(t>o.end+.06){
     const q=ss(o.end+.06,o.end+.42,t);
     x+=q*(i%2===0?-78:58)+q*25*Math.sin(t*5+i*7.2);y+=q*(i<2?-64:44)+q*17*Math.cos(t*6+i);
     const drift=ss(o.end+.37,o.end+.98,t);
     x=mix(x,793+403*Math.cos(t*1.85+i*1.61),drift);y=mix(y,585+272*Math.sin(t*2.23+i*1.61),drift);
   }
   let w=o.time===head?1:ss(head,o.time,t);
   if(w>0){pt=[mix(pt[0],x,w),mix(pt[1],y,w)-Math.sin(PI*w)*((i%2)*2-1)*26];txt=o.label}
 }
 if(t<at){
  let progress=ss(1.01+i*.03,at,t);
  pt=[mix(988,x,progress)+Math.sin(progress*PI)*(i%2===0?127:-235),mix(711,y,progress)+Math.sin(progress*PI)*(i<2?-348:185)]
 }
 pt=[limit(pt[0],154,1452),limit(pt[1],159,992)];
 if(t>27.05){
   let u=ss(27.05,27.84,t);
   pt=[mix(pt[0],797,u)+Math.sin(u*PI)*170*Math.cos(i*1.57+u*2.2),mix(pt[1],591,u)+Math.sin(u*PI)*145*Math.sin(i*1.57+u*2.2)]
 }
 return {x:pt[0],y:pt[1],txt}
}
function arrow(c,x,y,color,size=1){
 c.save();c.translate(x,y);c.scale(size,size);
 c.shadowColor='rgba(0,0,0,.55)';c.shadowOffsetY=2;c.shadowBlur=3;
 c.beginPath();c.moveTo(0,0);c.lineTo(6.2,26.4);c.lineTo(11.7,19.9);c.lineTo(17,28);c.lineTo(21.2,25.3);c.lineTo(15.7,17.7);c.lineTo(24.1,16.5);c.closePath();
 c.lineWidth=2.8;c.strokeStyle='#fff';c.lineJoin='round';c.stroke();c.shadowColor='transparent';c.fillStyle=color;c.fill();c.restore()
}
function ring(c,x,y,col,v,r=35){
 if(v<0||v>=1)return;
 c.save();c.globalAlpha*=.72*(1-v);c.fillStyle=col;c.beginPath();c.arc(x,y,7+r*ease(v),0,2*PI);
 c.strokeStyle=col;c.lineWidth=2.5;c.stroke();c.globalAlpha*=.17;c.fill();c.restore()
}
function tag(c,p,i,placed){
 const text='AI 0'+(i+1)+'   '+p.txt, w=114,h=31;
 let best=Infinity,bx,by;
 for(const [u,v] of [[17,21],[-w-6,22],[18,-h-6],[-w-9,-h-10],[22,52],[-w-16,52],[20,-h-36]]){
  let x=p.x+u,y=p.y+v;
  if(x<104||x+w>=1490||y<132||y+h>1048)continue;
  let cost=Math.abs(v)*.2+(u<0?12:0)+(v<0?9:0);
  for(let [tx,ty] of placed)cost+=Math.max(0,(w+3)-Math.abs(tx-x))*Math.max(0,(h+3)-Math.abs(ty-y));
  if(cost<best){best=cost;bx=x;by=y}
 }
 if(bx==null)return;
 placed.push([bx,by]);c.save();
 c.shadowColor='#0005';c.shadowOffsetY=3;c.shadowBlur=6;
 rect(c,bx,by,w,h,4,COLORS[i]);c.shadowColor='transparent';
 c.font='bold 16px "Microsoft YaHei",Arial';c.fillStyle='white';c.textBaseline='middle';c.textAlign='center';c.fillText(text,bx+w/2,by+16);c.restore()
}
function mini(i,t,leaders){
 let a=1.02+rnd(i+39)*.45,k=ss(a,a+.44,t);
 let j=i%4,who=leaders[j],step=.43+rnd(i+65)*.66,
 phase=t/step+rnd(i+104)*10,num=Math.floor(phase),alpha=ss(.12,.85,phase-num);
 function pos(n){
   let seed=i*1408+n*4+73;
   let fraction=limit(.27+rnd(seed+8)*.53);
   let sx=224+1115*rnd(seed),sy=158+803*rnd(seed+1);
   fraction=i<14?.05:mix(.05,fraction,ss(2.88,3.58,t));
   let x=mix(sx,who.x+(rnd(seed+3)-.5)*422,fraction),y=mix(sy,who.y+(rnd(seed+2)-.5)*334,fraction);
   return [x,y]
 }
 let p=pos(num),q=pos(num+1),u=i*2.399+(t-1)*1.3;
 let x=mix(p[0],q[0],alpha),y=mix(p[1],q[1],alpha)+28*Math.sin(PI*alpha+i*3);
 let burst=ss(1.49,2.74,t);
 x=mix(804+Math.cos(u)*(.75+.21*rnd(i))*620,x,burst);
 y=mix(595+Math.sin(u)*(.58+.33*rnd(i+103))*428,y,burst);
 x=mix(988,x,k);y=mix(711,y,k);
 let out=ss(26.95+rnd(i+321)*.22,27.75+rnd(i+241)*.22,t);
 let phi=i*2.4+4.3*out;
 x=mix(x,797,out)+Math.sin(out*PI)*Math.cos(phi)*171;
 y=mix(y,591,out)+Math.sin(out*PI)*Math.sin(phi)*143;
 return [limit(x,126,1462),limit(y,151,1020),k*(1-out**4),alpha]
}
function pointers(c,t,cam){
 c.save();
 if(t<=1.45){
  let [x,y]=origin(t);ring(c,578,330,'#657a97',(t-.18)/.36);ring(c,988,711,'#577394',(t-.89)/.33);
  if(t<.9&&t>.19){
    c.save();c.setLineDash([5,4]);c.strokeStyle='#506981';c.lineWidth=1.6;c.strokeRect(578,330,x-578,y-330);c.restore()
  }
  c.globalAlpha=1-ss(1.09,1.43,t);arrow(c,x,y,'#10111b',1.03);c.globalAlpha=1
 }
 if(t>1.03&&t<28){
  const leaders=[0,1,2,3].map(i=>lead(i,t,cam));
  for(let i=0;i<32;i++){
   let [x,y,u,a]=mini(i,t,leaders);if(u<.02)continue;
   let tint=COLORS[(i*7+2)%8];c.globalAlpha=u*.98;
   if(a<.08&&i%4===0)ring(c,x,y,tint,(t*2.36+rnd(i))%1,12);
   arrow(c,x,y,tint,(.51+.2*rnd(i+122))*(.62+.38*u))
  }
  c.globalAlpha=ss(1.04,1.25,t)*(1-ss(27.68,27.92,t));
  for(let i=3;i>=0;i--){
    let p=leaders[i],evt=team[i].find(e=>e.end<=t&&t<e.end+.29);
    if(evt){let [x,y]=pin(evt,evt.end);ring(c,cam.X(x+evt.b*GAP),cam.Y(y),COLORS[i],(t-evt.end)/.29,23)}
    arrow(c,p.x,p.y,COLORS[i],1.03)
  }
  c.globalAlpha=ss(1.47,1.72,t)*(1-ss(27.01,27.37,t));let placed=[];
  for(let i=0;i<4;i++)tag(c,leaders[i],i,placed)
 }
 if(t>=27.74){
  let q=ss(28.24,28.85,t),a=797+606*q,b=591+388*q;
  c.globalAlpha=ss(27.74,27.95,t)*(1-ss(28.93,29.32,t));
  ring(c,797,591,'#5A97F9',(t-28.16)/.38);
  arrow(c,a,b,'#111217',1.04)
 }
 c.restore()
}
function selectBox(c,x,y,w,h,col,diagonal=false,info=false) {
 if(w<7||h<6)return;
 c.strokeStyle=col;c.lineWidth=1.6;c.strokeRect(x,y,w,h);
 if(diagonal){
  c.save();c.globalAlpha*=.64;line(c,x,y,x+w,y+h,col);line(c,x+w,y,x,y+h,col);c.restore();
 }
 for(let u of [0,.5,1])for(let v of [0,.5,1])if(u!==.5||v!==.5){
   c.fillStyle='#fff';c.fillRect(x+u*w-3,y+v*h-3,6,6);c.strokeRect(x+u*w-3,y+v*h-3,6,6)
 }
 if(info){
   let tx=limit(x+w-32,120,1365),ty=limit(y+h-74,147,970);
   rect(c,tx,ty,106,49,2,'#24252be8');c.fillStyle='#fff';c.font='14px Arial';
   c.fillText('W: '+Math.round(w)+' px',tx+9,ty+20);c.fillText('H:  '+Math.round(h)+' px',tx+9,ty+38)
 }
}
function guides(c,t,cam){
 if(t>1.4&&t<3.69){
  c.save();c.globalAlpha=.71*(1-ss(3.29,3.69,t));
  [.032,.26,.5,.74,.968].forEach((x,i)=>{let a=ss(1.49+i*.086,1.81+i*.086,t);if(a>0)line(c,mix(98,cam.X(W*x),a),130,mix(98,cam.X(W*x),a),1052,'#00C8ED',1.35)});
  [.06,.285,.5,.715,.94].forEach((y,i)=>{let a=ss(1.63+i*.086,1.95+i*.086,t);if(a>0)line(c,98,mix(130,cam.Y(H*y),a),1496,mix(130,cam.Y(H*y),a),'#00C8ED',1.35)});c.restore();
  if(t<2.75)selectBox(c,cam.X(0),cam.Y(0),W*cam.z,H*cam.z*ss(1.47,2.62,t),'#458cfe',false,true);
 }
 let active=tabs.filter(o=>o.time<=t&&t<o.end+.075);
 let chosen=active.findLast(o=>o.mode==='place')||active.findLast(o=>o.mode==='type')||active.at(-1);
 if(chosen){
   let [x,y,w,h]=boxAt(chosen,t,cam);let selected=chosen.mode;
   if(selected==='type'){
     line(c,x,y+h-5,x+w,y+h-5,'#608BFF',1.3);
     if(t<chosen.end)line(c,x+w,y+2,x+w,y+h-3,'#FAF0DB',2);
   }else{
    let hot=selected==='place';
    if(t>chosen.end-.135&&t<chosen.end+.035){
     line(c,98,y+h,1496,y+h,'#fc4ddb',1);line(c,x,130,x,1052,'#fc4ddb',1);
     c.fillStyle='#ff5dce';c.font='13px "Microsoft YaHei"';c.fillText('对齐',x+4,y-6)
    }
    selectBox(c,x,y,w,h,'#619CFF',hot&&t<chosen.end-.03,(hot||selected==='box')&&t<chosen.end-.06)
   }
 }
 return chosen
}
