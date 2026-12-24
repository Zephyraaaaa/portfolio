/* Chrome, 1920 × 1080. All coordinates below are in half-size screen units. */
(function () {
  "use strict";
  const ui = "#535353", high = "#e3e3e3", mid = "#bcbcbc", stroke = "#333", active = "#272727";
  const icons = {
    select: "M3 1L10 8L6 8L3 11Z",
    direct: "M3 1L10 8L6 8L3 11Z",
    wand: "M2 11L8 5M7 1L8 2M11 2L10 3M10 6L11 7M4 4L6 4M4 8L5 9",
    lasso: "M6 8C1 9 0 3 4 2C10 0 13 6 10 8C6 11 2 6 5 5C8 4 8 11 3 11M9 8L11 10",
    pen: "M1.5 11L4 4L8 3L10 5L9 9Z M2 11L5.6 7.4 M7 2L11 6 M8 1L12 5 M6 6a1 1 0 1 0 .1 0",
    curve: "M1 10C4 10 6 8 6 5C6 2 9 1 11 1M2 6L6 5L9 7M4.8 4L7 4L7 6.2L4.8 6.2Z M2 10L3 11 M10 1L11 2",
    text: "M2 4V2H10V4M6 2V10M4 10H8",
    line: "M1.5 10.5L10.5 1.5",
    rect: "M1.5 2.5H10.5V10H1.5Z",
    brush: "M4 8L9 2Q12 0 11 3L6 9C6 11 3 11 1 10Q3 10 3 8Q4 7 6 9",
    pencil: "M1 11L2 8L9 1L11 3L4 10Z M7.8 2.2L9.8 4.2M2 8L4 10",
    eraser: "M1.5 8L7.5 1.5L11 5L5.5 11H4ZM4 5L8 9M4 11H11",
    rotate: "M2 5A4.6 4.6 0 1 1 3 9 M1 2V5H4 M5.7 6H6.2",
    scale: "M1 6V1H7V4M5 6H11V11H5ZM1 11H3M1 9V10",
    warp: "M1 10C10 4 3 1 2 4S10 5 11 2M4 6L9 11M8 8L11 7",
    mesh: "M1 2H11V10H1ZM1 2L11 10M1 10L11 2M6 2V10M1 6H11",
    transform: "M2 3H10V10H2Z M1 2H3V4H1Z M9 2H11V4H9ZM1 9H3V11H1ZM9 9H11V11H9Z",
    merge: "M5 9A3.7 3.7 0 1 1 8 5M5 8A3 3 0 1 1 11 8A3 3 0 0 1 5 8M2 4H6M2 6H5",
    grad: "M1 2H11V10H1Z M4 3V9 M5.5 3V9 M7 3V9 M8.5 3V9 M10 3V9",
    drop: "M2 8L8 2Q10 0 11 2L5 9L2 10Z M5 3L9 7M2 10L1 11",
    blend: "M1 1H5V5H1Z M5 6A2 2 0 1 0 9 6 A2 2 0 1 0 5 6M8 8H11V11H8Z M3 4L6 6",
    spray: "M2 4H6V11H2Z M3 4V2H5V4M7 3H8 M9 2H10M10 4H11 M9 6H10",
    graph: "M1 1V11H11 M3 8V5M5 8V3M7 8V6M9 8V2",
    crop: "M3 1V9H11 M1 3H9V11M5 5H7V7H5Z",
    hand: "M3 10L1 6Q1 4 3.7 6L3 2Q4 1 5 2L5.5 5V1Q6 0 7 1V5L8 2Q9 1 9 3L8.8 6L10 4Q12 3 10 8L9 11H4Z",
    zoom: "M1 5A4 4 0 1 1 9 5A4 4 0 1 1 1 5M8 8L11 11",
    home: "M1 6L6 1L11 6L10 6V11H7V7H5V11H2V6Z",
    bell: "M1 9Q3 8 3 5Q3 2 6 2Q9 2 9 5Q9 8 11 9Z M5 10Q6 12 7 10M6 2V1",
    layers: "M1 4L6 1L11 4L6 7Z M1 6L6 9L11 6M1 8L6 11L11 8",
    align: "M2 1V11M4 2H9V4H4ZM4 6H11V8H4Z M4 10H8",
    overlap: "M1 1H7V7H1ZM7 5H11V11H5V7",
    target: "M1 6A5 5 0 1 1 11 6A5 5 0 1 1 1 6M3 6A3 3 0 1 0 9 6A3 3 0 1 0 3 6",
    menu: "M2 3H10M2 6H10M2 9H10",
    eye: "M1 6Q6 0 11 6Q6 12 1 6Z M4 6A2 2 0 1 0 8 6A2 2 0 1 0 4 6",
    page: "M2 1H7L10 4V11H2Z M7 1V4H10",
    add: "M1 1H11V11H1ZM3 6H9M6 3V9",
    bin: "M1 3H11M3 3L4 11H9L10 3M5 3V1H7V3M5.5 5V9M7.5 5V9",
    filter: "M1 2H11M3 5H9M5 8H7",
    arrow: "M1 4L6 9L11 4",
    play: "M3 1L10 6L3 11Z"
  };
  const tools = ["select","direct","wand","lasso","pen","curve","text","line","rect","brush","pencil","eraser","rotate","scale","warp","transform","merge","blend","mesh","grad","drop","blend","spray","graph","crop","hand","pencil","zoom"];
  const pal = ["#fff","#fff","#141414","#027663","#058eb7","#096fb9","#a13a48","#ed5b45","#ef9c1f","#fcdb48","#94eacc","#10455b","#ed493a","#e58866","#75d23e","#b05686","#5449a0","#835b48","#ad9da0","#666"];
  const pathCache = {};
  let c, cached;
  function rect(x,y,w,h,col) {c.fillStyle=col;c.fillRect(x,y,w,h);}
  function edge(x,y,w,h,col=stroke) {c.strokeStyle=col;c.lineWidth=.5;c.strokeRect(x+.25,y+.25,w-.5,h-.5);}
  function label(str,x,y,sz=7,col=high,align="left") {
    c.fillStyle=col;c.font=sz+'px "Microsoft YaHei UI","Microsoft YaHei","Segoe UI",sans-serif';
    c.textAlign=align;c.textBaseline="middle";c.fillText(str,x,y);
  }
  function ico(key,x,y,w=9,col=mid,fill=false,lw=.95) {
    const p=pathCache[key]||(pathCache[key]=new Path2D(icons[key]));
    c.save();c.translate(x,y);c.scale(w/12,w/12);c.lineWidth=lw;c.strokeStyle=col;
    c.lineJoin="round";c.lineCap="round";if(fill){c.fillStyle=col;c.fill(p);} c.stroke(p);c.restore();
  }
  function noFill(x,y,s) {
    rect(x,y,s,s,"white");edge(x,y,s,s,"#1a1a1a");c.strokeStyle="#eb3131";c.lineWidth=.9;
    c.beginPath();c.moveTo(x+1,y+s-1);c.lineTo(x+s-1,y+1);c.stroke();
  }
  function dropdown(x,y,w,s,co="#424242") {
    rect(x,y,w,11,co);edge(x,y,w,11,"#626262");
    if(s)label(s,x+3,y+5.5,6.4);ico("arrow",x+w-8,y+3,5,high);
  }
  function tabs(y,names) {
    rect(779,y,181,15,"#404040");rect(779,y,181,.5,stroke);
    let x=780;names.forEach((n,i)=>{
      const w=n.length*7+11;rect(x,y+.5,w,14.5,i? "#464646":ui);label(n,x+5,y+8,6.7,i?mid:high);x+=w+.6;
    });ico("menu",946,y+4,7);
  }
  function staticUI() {
    rect(0,0,960,55,ui);rect(0,35,960,20,"#414141");rect(0,35,960,.5,stroke);
    rect(0,35.5,960,.5,"#636363");rect(40,36,189,19,"#5b5b5b");rect(0,54.5,960,.5,stroke);
    // neutral document glyph, home and main commands
    rect(5,4,10,9,"#301b10");ico("pen",6.5,5,7,"#fca737",false,1.5);ico("home",22,3.5,10,mid,true);
    rect(40,3,.5,10,stroke);
    ["文件(F)","编辑(E)","对象(O)","文字(T)","选择(S)","效果(C)","视图(V)","窗口(W)","帮助(H)"].forEach((s,i)=>label(s,49+i*31.3,8,6.7));
    ico("bell",828,3,9,mid,true);rect(835,3,3,3,"#41a8ff");
    ico("zoom",846,3.5,9);rect(862,2,.5,12,stroke);ico("align",875,3,10);ico("rect",895,3,9);
    rect(916,6,5,1,mid);ico("overlap",930,1,8);label("×",948,5,10);
    label("»",3,40,7,mid);label("×",220,45,7,mid);
    rect(52,20,.5,12,"#414141");dropdown(60,21,22);dropdown(85,21,22);noFill(86,21,11);
    label("描边：",114,26,6.5);dropdown(138,21,41);label("↕",139,26,7);
    label("不透明度：",311,26,6.4);dropdown(346,21,39,"100%");label("样式：",389,26,6.4);
    dropdown(410,21,22);rect(411,21.5,10,10,"#e3e3e3");
    [["文档设置",439,38],["首选项",480,38]].forEach(([n,x,w])=>{edge(x,21,w,11,"#808080");label(n,x+w/2,26.5,6.2,high,"center");});
    ico("transform",524,21,10);ico("arrow",537,24,5);ico("overlap",553,21,9);rect(556,21,4,3,"#3397e3");
    ico("menu",942,22,8);ico("align",915,22,8);
    // tool palette
    rect(0,44,40,496,ui);rect(39.5,36,.5,504,stroke);
    tools.forEach((k,i)=>{let x=7+16*(i%2),y=55+13.55*(i>>1);ico(k,x,y,10.5,mid,k==="direct");
      if(i>3&&i%4!==3) {rect(x+9,y+10,2,.5,mid);rect(x+10,y+9,1,1,mid);}
    });
    noFill(14,270,21);rect(18.5,274.5,12,12,ui);edge(18,274,13,13,"#252525");
    rect(3,284,6,6,"#171717");rect(5,286,5,5,"#fff");edge(5,286,5,5);label("↔",28,264,8);
    rect(3,295,10,10,active);rect(5,297,6,6,"#123969");ico("grad",15,296,8);noFill(27,296,7);
    rect(4,309,9,9,active);ico("overlap",5,310,7);ico("overlap",16,310,7);ico("overlap",27,310,7);
    ico("overlap",15,322,11);label("•••",20,346,7,high,"center");
    // panel dock
    rect(756,36,204,504,ui);rect(756,36,.5,504,stroke);rect(778,36,1,504,stroke);
    rect(756.5,36,203.5,8,"#404040");label("»",770,40,8);label("»",948,40,8);
    ["transform","align","overlap","merge","menu","grad","target","layers","text","crop","zoom"].forEach((k,i)=>{
      let y=47+i*17.5+Math.floor(i/2)*2;ico(k,762,y,11,mid,false,1.2);
      if(i%2)rect(757,y+15,21,.6,"#383838");
    });
    tabs(44,["颜色","色板","渐变","描边"]);dropdown(807,67,27,"RGB");
    noFill(791,71,12);noFill(843,70,8);rect(851,70,8,8,"#111");rect(860,70,8,8,"#fafafa");
    label("#",897,74,7);rect(905,68,44,12,"#424242");
    let g=c.createLinearGradient(786,0,952,0);
    ["#ee251c","#fff000","#12ec15","#07efff","#153bed","#f30df4","#fa0521"].forEach((v,i)=>g.addColorStop(i/6,v));
    rect(785,87,168,32,g);g=c.createLinearGradient(0,88,0,119);
    g.addColorStop(0,"white");g.addColorStop(.47,"rgba(255,255,255,0)");g.addColorStop(.55,"rgba(0,0,0,0)");g.addColorStop(1,"#050505");
    rect(785,87,168,32,g);edge(785,87,168,32,"#191919");
    pal.forEach((v,i)=>{rect(786+8.35*i,125,8.35,8,v);edge(786+8.35*i,125,8.35,8);});noFill(786,125,8);
    tabs(140,["导航器","信息","文档信息"]);rect(779,155,181,95,"#3d3d3d");
    dropdown(780,251,44);rect(838,256,101,.6,"#2c2c2c");rect(838,256.7,101,.5,"#777");
    label("▲",827,258,6);label("▲",944,256.5,10);
    tabs(265,["图层","画板","属性","库"]);rect(785,286,153,12,"#414141");ico("zoom",789,288,8);label("搜索",801,292,6.5,mid);ico("filter",942,287,10);
    rect(779,301,181,1,stroke);rect(779,519,181,1,stroke);rect(779,520,181,.5,"#686868");
    ["zoom","align","target","page","overlap","add","bin"].forEach((k,i)=>ico(k,830+18.5*i,526,9));
    rect(953,302,6,217,"#494949");
    // status bar and scroll gutters
    rect(40,526,716,14,ui);rect(40,526,716,.5,stroke);dropdown(42,528,42);dropdown(86,528,30,"0°");
    label("◀  ◀",120,533,6);dropdown(142,528,29,"1");label("▶  ▶",173,533,6);
    rect(330,529,418,8,"#414141");rect(496,529,57,8,"#686868");ico("play",319,531,5,mid,true);label("‹",332,533);label("›",749,533);
    rect(748,55,8,471,"#444");rect(749,238,6,63,"#696969");label("⌃",749,64,8);label("⌄",749,521,8);
    rect(40,55,708,10,"#444");rect(40,65,9,461,"#444");
    rect(48.5,55,.5,471,stroke);rect(40,64.5,708,.5,stroke);ico("line",41,56,6,"#777");
  }
  function rulers(zoom,view,nav) {
    const z=zoom/100,step=[1,2,5,10,20,25,50,100,200,250,500,1000,2000,5000].find(s=>s*z>=36)||10000;
    function ruler(x,y,length,axis) {
      c.save();c.translate(x,y);if(axis)c.rotate(-Math.PI/2);
      c.beginPath();c.rect(0,0,length,9.5);c.clip();
      const frac=view[axis],span=view[axis+2],start=span?frac*length/span:0;
      const unit=step*z/10;
      for(let i=Math.floor(start/unit);i<=(start+length)/unit;i++) {
        let pos=i*unit-start;
        if(axis)pos=length-pos;
        let h=i%10===0?6:i%5===0?3.5:1.7;
        rect(Math.round(pos*2)/2,9-h,.4,h,"#bababa");
        if(i%10===0)label(String(i*step/10),pos+1,3.25,5.3,"#bdbdbd");
      }
      c.restore();
    }
    ruler(49,55,699,0);ruler(40,526,461,1);
  }
  function drawThumb(img,x,y,w,h) {
    const iw=img.naturalWidth||img.width,ih=img.naturalHeight||img.height;
    if(!iw||!ih)return [x,y,w,h];
    const k=Math.min(w/iw,h/ih),a=k*iw,b=k*ih,u=x+(w-a)/2,v=y+(h-b)/2;
    c.drawImage(img,u,v,a,b);return [u,v,a,b];
  }
  window.drawEditor=function(ctx,state={}) {
    if(!cached){
      cached=document.createElement("canvas");cached.width=1920;cached.height=1080;
      c=cached.getContext("2d");c.scale(2,2);staticUI();
    }
    c=ctx;c.save();
    try {
      c.setTransform(2,0,0,2,0,0);c.globalAlpha=1;c.globalCompositeOperation="source-over";c.shadowColor="transparent";c.filter="none";
      c.beginPath();c.rect(0,0,960,540);c.rect(49,65,699,461);c.clip("evenodd");
      c.drawImage(cached,0,0,960,540);
      const {tool="选择",doc="IP 展板.ai",color="#ffffff",nav,view=[0,0,1,1],status=""}=state;
      let layers=(state.layers&&state.layers.length)?state.layers:[{name:"图层 1",color:"#6bb4f0"}];
      const zoom=Math.max(.25,Number(state.zoom)||16.67),pct=Number(zoom.toFixed(2))+"%";
      const index=({"选择":0,"直接选择":1,"文字":6,"矩形":8,"缩放":27})[tool]||0;
      const x=7+16*(index%2),y=55+13.55*(index>>1);
      rect(x-2.5,y-1.5,15.5,13.5,active);edge(x-2.5,y-1.5,15.5,13.5,"#686868");
      ico(tools[index],x,y,10.5,high,index===1);
      label(tool==="文字"?"文字":tool==="矩形"?"路径":"未选择对象",9,26,6.7);
      if(tool==="文字"){dropdown(183,21,68,"思源黑体 CN");dropdown(257,21,50,"36 pt");}
      else{dropdown(183,21,62,"基本");dropdown(248,21,59,"3 pt 圆形");}
      const shortDoc=doc.length>19?doc.slice(0,13)+"…"+doc.slice(-4):doc;
      label(shortDoc+"  @  "+pct+" (RGB/预览)",47,45.3,6.8);
      rect(61,21.5,10,10,color);edge(61,21.5,10,10,"#8b8b8b");
      rect(3.5,260,21.5,21.5,color);edge(3.5,260,21.5,21.5,"#1f1f1f");
      rect(785.5,65.5,11.5,11.5,color);edge(785.5,65.5,11.5,11.5);
      label(color.slice(1).toUpperCase(),909,74,6.4);
      if(nav) {
        const [nx,ny,nw,nh]=drawThumb(nav,783,159,172,87);
        c.save();c.beginPath();c.rect(nx,ny,nw,nh);c.clip();
        edge(nx+view[0]*nw,ny+view[1]*nh,view[2]*nw,view[3]*nh,"#ff655b");c.restore();
      }
      label(pct,784,256.5,6.2);label("▲",843+Math.min(90,zoom*.55),259.5,6.5);
      for(let i=0;i<Math.min(12,layers.length);i++) {
        const l=layers[i],dy=302+18*i;
        rect(780,dy,172,17.5,i?ui:"#4d6174");rect(780,dy+17.5,172,.5,"#3b3b3b");
        [793,804,820,932].forEach(a=>rect(a,dy,.5,18,"#464646"));
        ico("eye",782.5,dy+4.5,8.8,high);rect(805,dy,2.8,17.5,l.color||"#6cbcff");ico("play",812,dy+6,5.5,high,true);
        rect(822,dy+2,14,14,"#fff");if(l.thumb)drawThumb(l.thumb,822,dy+2,14,14);edge(822,dy+2,14,14);
        c.save();c.beginPath();c.rect(839,dy,92,17.5);c.clip();label(l.name||("图层 "+(i+1)),841,dy+9,6.6);c.restore();
        c.beginPath();c.arc(938.5,dy+9,2.9,0,2*Math.PI);c.lineWidth=.7;c.strokeStyle=high;c.stroke();
        if(!i)rect(944,dy+7,4,4,l.color||"#6cbcff");
      }
      if(layers.length>12)rect(954,303,4,215*12/layers.length,"#828282");
      label(layers.length+" 个图层",785,531.5,6.6,mid);
      label(pct,45,533.5,6.1);label(tool,257,533.5,6.7,high,"center");
      if(status){rect(196,528,54,10,"#2b8be1");label(status,223,533,6.3,"white","center");}
      rulers(zoom,view,nav);
    }finally{c.restore();}
  };
})();
