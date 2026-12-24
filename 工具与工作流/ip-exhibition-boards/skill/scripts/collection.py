"""Two leads, ten chapters and a family of independent illustration and merchandise files."""
from pathlib import Path
import argparse
import json
import math
import hashlib
from boards import (Project, BG, BLOCK, PHOTO, ART, CAST, HEAD, COPY, FOLIO, CNB,
                    CN, EN, DISPLAY, export_args, color)

SLOTS = {"view":6, "emoji":12, "look":10, "head":10, "scene":10}
COUNTS = dict(views=6, expressions=12, characters=10, posters=10, cards=10,
              stickers=1, magnets=4, covers=6, straps=4, notebooks=7,
              charms=14, shakers=4, rockers=6)


def verify_brief(d, p, draw, backdrop):
    for field,count in dict(names=2,jobs=10,story=4,sections=4,expressions=6,colors=6,productNotes=2).items():
        if not isinstance(d.get(field),list) or len(d[field])!=count:
            raise ValueError(f"{field}: supply {count} entries")
    for field,count in (("names",3),("jobs",4),("sections",2)):
        if any(not isinstance(v,list) or len(v)!=count for v in d[field]):
            raise ValueError(f"{field}: expected rows of {count} fields")
    for hexcode in d["colors"]:
        if color(hexcode)=="none":
            raise ValueError("Use opaque palette colors")
    for field in ("hero","plush","rocker"):
        p.asset(d[field])
    for kind,n in SLOTS.items():
        if (backdrop if kind=="scene" else draw) is not None:
            continue
        if len(d.get(kind,[]))!=n:
            raise ValueError(f"{kind}: supply {n} individual images")
        seen=set()
        for name in d[kind]:
            p.asset(name)
            digest=hashlib.sha256(p.assets[name][0].read_bytes()).digest()
            if digest in seen:
                raise ValueError(f"Duplicate {kind} image: {name}")
            seen.add(digest)


class Collection:
    def __init__(self,d,root,draw=None,backdrop=None):
        self.d=d
        self.p=Project(root,scale=d.get("scale",1),title=d["title"],type_style=d.get("type_style","classic"))
        verify_brief(d,self.p,draw,backdrop)
        self.ink,self.paper,self.gold,self.red,self.lilac,self.mint=d["colors"]
        self.draw,self.scene=draw,backdrop
        self.palette=[self.gold,self.lilac,self.red,self.mint]
        self.brand=d["english"]
        self.jobs=d["jobs"]

    def art(self,b,g,kind,i,x,y,s):
        if self.draw:
            self.draw(b,g,kind,i,x,y,s)
        else:
            b.image(CAST,g,f"{kind} {i+1:02}",self.d[kind][i],x,y,s,s)

    def star(self,b,g,x,y,r,c):
        pts=[(x+math.cos(j*math.pi/4)*r*(.26 if j%2 else .72),
              y+math.sin(j*math.pi/4)*r*(.26 if j%2 else 1)) for j in range(8)]
        b.poly(ART,g,"星芒",pts,c)

    def label(self,b,x,y,w,name,en):
        b.text(HEAD,name,x,y,name,40,self.paper,CNB,w*.51)
        b.text(COPY,name,x+w,y,en,24,self.gold,EN,w*.48,"right")
        b.box(ART,name,"细线",x,y+18,w,2,self.lilac)

    def page(self,n):
        label,en=self.d["sections"][n-1]
        b=self.p.board(f"0{n}  {label}")
        g="系列标记"
        b.box(BG,g,"底纸",0,0,1600,2256,self.ink)
        for j in range(32):
            b.box(BLOCK,g,"片孔",57+j*47,30,24,12,self.lilac,3)
        b.text(FOLIO,g,54,99,self.brand,34,self.gold,EN,580)
        b.text(FOLIO,g,1546,99,self.d["series"],25,self.paper,EN,785,"right")
        b.box(FOLIO,g,"页线",54,2146,1492,3,self.paper)
        b.text(FOLIO,g,54,2214,self.d["title"]+"     /     "+label,32,self.paper,CNB,620)
        b.text(FOLIO,g,1538,2215,f"0{n}   /   04",35,self.gold,EN,220,"right")
        for j in range(4):
            self.star(b,g,743+j*38,2204,12,self.palette[j])
        if n>1:
            b.text(HEAD,"页标题",48,253,label,118,self.gold,CNB,935)
            b.text(HEAD,"页标题",1544,246,en,70,self.lilac,DISPLAY,543,"right")
        return b

    def cast(self):
        b=self.page(1)
        d=self.d
        g="主视觉"
        b.image(PHOTO,g,"主题场景",d["hero"],632,150,912,608)
        b.box(ART,g,"画框",624,142,928,624,"none",stroke=self.paper,sw=3)
        title=self.brand.split(" ",1)
        if len(title)==2:
            for j,t in enumerate(title):
                b.text(HEAD,g,49,278+j*132,t,156,self.gold,DISPLAY,541)
        else:
            b.text(HEAD,g,49,332,self.brand,150,self.gold,DISPLAY,546)
        b.text(HEAD,g,51,529,d["title"],102,self.paper,CNB,539)
        b.text(COPY,g,54,602,d["tagline"],39,self.lilac,CNB,533)
        for j,line in enumerate(d["story"]):
            b.text(COPY,g,55,655+j*37,line,25,self.paper,CN,540)
        for i,c in enumerate(d["colors"]):
            x=54+i*250
            b.box(BLOCK,"主色谱","色样",x,831,242,65,c,stroke=self.paper if i==0 else c,sw=2)
            b.text(COPY,"主色谱",x+121,874,c,27,self.paper if i==0 else self.ink,EN,220,"center")
        self.label(b,54,986,1492,"角色三视图","CHARACTER TURNAROUND")
        for p,(name,en,trait) in enumerate(d["names"]):
            x=54+758*p
            g="形象 · "+name
            b.box(BLOCK,g,"图鉴纸",x,1042,734,448,self.paper)
            b.box(BLOCK,g,"标记",x,1042,734,83,self.palette[p])
            b.text(HEAD,g,x+20,1101,name,46,self.ink,CNB,193)
            b.text(COPY,g,x+710,1100,en,41,self.ink,DISPLAY,450,"right")
            for k,view in enumerate(["正面","侧面","背面"]):
                u=x+13+k*238
                start=len(b.items)
                self.art(b,name+" · "+view,"view",3*p+k,u,1144,232)
                b.collect(start,name+" · "+view,u,1144,232,232,"views")
                b.text(COPY,g,u+116,1402,view,22,self.ink,CNB,145,"center")
            b.text(COPY,g,x+367,1460,trait,28,self.ink,CNB,680,"center")
        self.label(b,54,1570,1492,"表情练习","EXPRESSION SHEET")
        for i in range(12):
            j=i%6
            name=d["names"][i//6][0]+" · "+d["expressions"][j]
            x=66+j*250
            y=1612+(i//6)*246
            start=len(b.items)
            self.art(b,name,"emoji",i,x+15,y,198)
            b.collect(start,name,x+15,y,198,198,"expressions")
            if i>=6:
                b.text(COPY,name,x+114,2105,d["expressions"][j],27,self.paper,CNB,205,"center")

    def chapters(self):
        b=self.page(2)
        self.label(b,54,353,1492,"十种装扮","THE LINEUP")
        for i,(job,en,scene,caption) in enumerate(self.jobs):
            x=54+i%5*301
            y=405+(i//5)*304
            g=f"{i+1:02} · {job}"
            b.box(BLOCK,g,"衬底",x,y,288,288,self.palette[i%4])
            start=len(b.items)
            self.art(b,g,"look",i,x+30,y+6,228)
            b.collect(start,g,x+30,y+6,228,228,"characters")
            # Keep the number and caption below the entire image slot, including corner details.
            b.text(COPY,g,x+12,y+267,f"{i+1:02}",23,self.ink,EN,34)
            b.text(COPY,g,x+144,y+267,job,29,self.ink,CNB,182,"center")
        self.label(b,54,1070,1492,"场景海报","STORY POSTERS")
        for i,(job,en,scene,caption) in enumerate(self.jobs):
            x=54+(i%5)*301
            y=1121+(i//5)*496
            w,h=288,432
            g=f"{i+1:02} · {scene}"
            start=len(b.items)
            if self.scene:
                self.scene(b,g,i,x,y,w,h)
            else:
                b.image(PHOTO,g,"场景画面",self.d["scene"][i],x,y,w,h)
                b.box(ART,g,"标题背景",x,y,w,85,self.ink)
            b.text(HEAD,g,x+144,y+45,scene,33,self.paper,CNB,265,"center")
            b.text(COPY,g,x+144,y+76,f"{i+1:02}  /  {en}",20,self.gold,EN,260,"center")
            self.art(b,g,"look",i,x+30,y+150,228)
            b.box(BLOCK,g,"图注底色",x,y+h,w,49,self.paper)
            b.text(COPY,g,x+144,y+h+33,caption,22,self.ink,CNB,264,"center")
            b.collect(start,g,x,y,w,h+49)

    def prints(self):
        b=self.page(3)
        self.label(b,54,331,1492,"收藏小卡","TRADING CARDS")
        for i,(job,en,_,_) in enumerate(self.jobs):
            x=54+150*i
            g=f"小卡 {i+1:02} · {job}"
            start=len(b.items)
            c=self.palette[i%4]
            b.box(BLOCK,g,"票面",x,374,142,208,c,5)
            b.box(ART,g,"内框",x+7,381,128,194,"none",3,self.ink,1.8)
            b.text(COPY,g,x+71,410,f"No. {i+1:02}",19,self.ink,EN,104,"center")
            self.art(b,g,"look",i,x+7,415,128)
            b.text(COPY,g,x+71,565,job,19,self.ink,CNB,115,"center")
            b.collect(start,g,x,374,142,208,"cards")
        self.label(b,54,655,736,"贴纸包","STICKERS")
        self.label(b,827,655,719,"冰箱贴","MAGNETS")
        start=len(b.items)
        b.box(BLOCK,"贴纸","衬纸",54,705,736,485,self.lilac,18)
        for i,(u,v,s) in enumerate([(17,10,165),(190,30,153),(366,9,153),(544,31,161),
                                    (75,164,162),(268,150,187),(475,178,164),
                                    (4,316,165),(212,334,143),(552,330,151)]):
            g="贴纸 · "+self.jobs[i][0]
            x,y=54+u,705+v
            b.dot(ART,g,"贴纸白边",x+s/2,y+s/2,s*.494,s*.49,self.paper)
            self.art(b,g,"head",i,x,y,s)
        for u,v in ((610,932),(490,1114),(316,752),(215,969)):
            self.star(b,"贴纸",u,v,16,self.gold)
        b.text(COPY,"贴纸",508,1158,self.brand,32,self.ink,DISPLAY,197,"center")
        b.collect(start,"贴纸组合",54,705,736,485,"stickers")
        for i in range(4):
            x,y=827+365*(i%2),705+248*(i//2)
            g="磁贴 · "+self.jobs[i][0]
            start=len(b.items)
            c=self.palette[i]
            b.box(BLOCK,g,"圆角磁贴",x,y,353,237,c,24)
            b.box(ART,g,"内框",x+11,y+11,331,215,"none",17,self.ink,3)
            b.dot(ART,g,"圆章",x+117,y+118,92,92,self.paper)
            self.art(b,g,"head",i,x+27,y+28,180)
            b.text(HEAD,g,x+270,y+127,f"{i+1:02}",82,self.ink,DISPLAY,111,"center")
            b.text(COPY,g,x+270,y+170,self.jobs[i][0],23,self.ink,CNB,118,"center")
            b.collect(start,g,x,y,353,237,"magnets")
        self.label(b,54,1264,1492,"封面实验","COVER STUDIES")
        for i in range(6):
            x=54+i*250
            y=1314
            g="封面 · "+self.jobs[i][0]
            start=len(b.items)
            c=self.palette[i%4]
            fg,bg=(self.ink,c) if i%2==0 else (c,self.paper)
            b.box(BLOCK,g,"封面纸",x,y,242,302,bg)
            b.box(BLOCK,g,"书脊",x,y,8,302,self.ink if i%2 else self.paper)
            b.text(HEAD,g,x+18,y+58,self.jobs[i][1],48,self.ink,DISPLAY,210)
            b.text(COPY,g,x+19,y+91,self.d["title"],19,self.ink,CNB,136)
            b.text(COPY,g,x+221,y+91,"#0"+str(i+1),19,self.ink,EN,64,"right")
            b.dot(ART,g,"装饰圆",x+125,y+195,93,93,self.paper if i%2==0 else fg)
            self.art(b,g,"look",i,x+29,y+96,196)
            b.collect(start,g,x,y,242,302,"covers")
        self.label(b,54,1701,710,"织带挂件","STRAPS")
        self.label(b,804,1701,742,"口袋本","NOTEBOOKS")
        for i in range(4):
            y=1746+93*i
            start=len(b.items)
            g="织带 · "+self.jobs[i][0]
            b.dot(ART,g,"挂环",93,y+38,29,29,"none",self.paper,8)
            b.box(BLOCK,g,"织带",111,y,644,76,self.palette[i],13)
            b.dot(ART,g,"金属扣",134,y+38,10,10,self.ink)
            self.art(b,g,"head",i,160,y+2,72)
            b.text(COPY,g,254,y+48,self.jobs[i][2],28,self.ink,CNB,250)
            b.text(COPY,g,735,y+48,self.brand,22,self.ink,EN,210,"right")
            b.collect(start,g,54,y,710,76,"straps")
        for i in range(7):
            x=816+182*(i%4)+(91 if i>=4 else 0)
            y=1746+190*(i//4)
            g="口袋本 · "+self.jobs[i][0]
            start=len(b.items)
            b.box(BLOCK,g,"封皮",x+9,y,151,169,self.palette[(i+1)%4],9)
            for k in range(6):
                b.box(ART,g,"线圈",x,y+19+k*24,22,6,self.paper,2)
            self.art(b,g,"head",i,x+26,y+7,119)
            b.text(COPY,g,x+87,y+150,self.jobs[i][0],20,self.ink,CNB,126,"center")
            b.collect(start,g,x,y,160,169,"notebooks")

    def toys(self):
        b=self.page(4)
        for i,key in enumerate(("plush","rocker")):
            x=54+i*756
            g=self.d["productNotes"][i]
            b.image(PHOTO,g,"产品概念图",self.d[key],x,307,736,491)
            b.text(COPY,g,x,848,g,28,self.paper,CNB,726)
        self.label(b,54,936,1492,"头像与全身挂件","CHARM COLLECTION")
        for i in range(14):
            head=i<4
            k=i if head else i-4
            s=202 if head else 179
            x=65+212*(k%2) if head else 514+(k%5)*205
            y=(986 if head else 988)+(k//(2 if head else 5))*218
            g=("头像挂件" if head else "全身挂件")+" · "+self.jobs[k][0]
            start=len(b.items)
            b.dot(ART,g,"金属环",x+s/2,y+21,16,16,"none",self.palette[k%4],6)
            b.box(ART,g,"连接带",x+s/2-7,y+34,14,60 if head else 33,self.palette[k%4],3)
            self.art(b,g,"head" if head else "look",k,x+(s-170)/2,y+37,170)
            b.collect(start,g,x,y,s,208,"charms")
        self.label(b,54,1495,716,"摇摇乐","SHAKERS")
        self.label(b,805,1495,741,"不倒翁","ROLY-POLY TOYS")
        for i in range(4):
            x,y=54+363*(i%2),1545+293*(i//2)
            c=self.palette[i]
            g="摇摇乐 · "+self.jobs[i][0]
            start=len(b.items)
            b.box(BLOCK,g,"外壳",x,y+32,351,242,c,28)
            b.box(BLOCK,g,"透明仓示意",x+19,y+53,313,158,self.paper,21,self.ink,4)
            self.art(b,g,"head",i,x+115,y,121)
            for j,(dx,dy,sz) in enumerate(((31,67,78),(239,76,72),(44,123,81),(142,114,88),(245,132,70))):
                self.art(b,g,"head",(i*2+3*j+2)%10,x+dx,y+dy,sz)
            for sx,sy,col in ((128,119,self.red),(222,110,self.gold),(233,172,self.lilac),(124,177,self.mint)):
                self.star(b,g,x+sx,y+sy,12,col)
            b.dot(ART,g,"摇杆",x+42,y+244,15,15,self.ink)
            b.box(ART,g,"投币口",x+251,y+237,68,12,self.ink,4)
            b.text(COPY,g,x+88,y+252,"PLAY   /   0"+str(i+1),21,self.ink,EN,150)
            b.collect(start,g,x,y,351,274,"shakers")
        for i in range(6):
            x,y=805+(i%3)*251,1545+293*(i//3)
            g="不倒翁 · "+self.jobs[i][0]
            start=len(b.items)
            b.box(BLOCK,g,"底卡",x,y,239,274,self.paper,8)
            b.dot(ART,g,"配重球",x+119,y+157,78,71,self.palette[(i+2)%4],self.ink,3)
            self.art(b,g,"head",i,x+21,y+1,196)
            self.star(b,g,x+119,y+204,16,self.ink)
            b.text(COPY,g,x+119,y+259,self.jobs[i][0],22,self.ink,CNB,195,"center")
            b.collect(start,g,x,y,239,274,"rockers")

    def compose(self):
        self.cast()
        self.chapters()
        self.prints()
        self.toys()
        from collections import Counter
        got=Counter(cat for cat,*_ in self.p.parts)
        if got!=COUNTS:
            raise ValueError(f"Unexpected asset counts: {got}")
        return self.p


def run(draw=None,backdrop=None,project=None):
    ap=argparse.ArgumentParser(description="Build a two-lead character collection in a new directory.")
    ap.add_argument("manifest",type=Path)
    ap.add_argument("destination",type=Path)
    export_args(ap)
    a=ap.parse_args()
    data=json.loads(a.manifest.read_text(encoding="utf-8-sig"))
    engine=project or Collection
    p=engine(data,a.manifest.parent,draw,backdrop).compose()
    p.export(a.destination,previews=not a.skip_browser,ai=a.ai,video=not a.no_video,overlay=a.overlay)
    print(f"Exported {len(p.parts)} individual SVGs")


if __name__=="__main__":
    run()
