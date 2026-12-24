"""Four-beat editorial layout. A project can use compose() with a custom role illustrator."""
import argparse
import json
from pathlib import Path
from boards import (Project, BG, BLOCK, PHOTO, ART, CAST, HEAD, COPY, FOLIO,
                    CN, CNB, EN, DISPLAY, export_args, color)


def compose(d, root, draw_role=None, decorate=None, poster_detail=None):
    roles = d["roles"]
    if len(roles) != 4:
        raise ValueError("Use four story beats. A single character can fill four different roles.")
    paper, ink, accent = map(color, d["colors"])
    p = Project(root,scale=d.get("scale",1),title=d["title"],type_style=d.get("type_style","classic"))
    if draw_role is None:
        for role in roles:
            for key in ("art","alt"):
                p.asset(role[key])
    for key in ("hero","family","product","space"):
        p.asset(d[key])

    def character(b,i,x,y,size,alt=False,tag="角色"):
        g = f"{tag} · {i+1:02} {roles[i]['name']}"
        start = len(b.items)
        if draw_role:
            draw_role(b,g,i,x,y,size,alt)
        else:
            b.image(CAST,g,"动作" if alt else "常态",roles[i]["alt" if alt else "art"],x,y,size,size)
        if tag in ("常态","动作"):
            b.collect(start,g,x,y,size,size,"characters")

    def rule(b, x,y,w,fill,sw=3):
        b.box(ART,"分栏线","横线",x,y,w,sw,fill)

    def page(i, fg, bg):
        b = p.board(f"{i:02} "+d["sections"][i-1][0])
        b.box(BG,"页面","纸色",0,0,1600,2256,bg)
        g="页眉"
        b.text(FOLIO,g,64,83,d["english"],30,fg,EN,450)
        b.text(FOLIO,g,800,83,d["sections"][i-1][1],26,fg,EN,590,"center")
        b.text(FOLIO,g,1536,83,f"0{i}    /    04",29,fg,EN,210,"right")
        rule(b,64,112,1472,fg)
        rule(b,64,2142,1472,fg)
        b.text(FOLIO,"页尾",64,2207,d["title"]+"    /    "+d["sections"][i-1][0],28,fg,CNB,760)
        b.text(FOLIO,"页尾",1536,2207,d["signature"],25,fg,EN,650,"right")
        if decorate:
            decorate(b,i,fg,bg)
        return b

    def heading(b,fg):
        b.text(HEAD,"主标题",60,284,d["sections"][len(p.boards)-1][0],122,fg,CNB,950)
        b.text(HEAD,"主标题",1536,282,d["sections"][len(p.boards)-1][2],33,fg,CNB,520,"right")

    # 01. Identity and family
    b = page(1, ink, paper)
    b.text(HEAD,"品牌字",55,309,d["title"],174,ink,CNB,727)
    b.text(HEAD,"品牌字",1540,307,d["english"],181,accent,DISPLAY,692,"right")
    b.image(PHOTO,"主视觉","故事场景",d["hero"],64,365,1472,982)
    b.text(HEAD,"概念",62,1481,d["slogan"],71,ink,CNB,735)
    for j,line in enumerate(d["intro"]):
        b.text(COPY,"概念",825,1438+j*56,line,30,ink,CN,707)
    rule(b,64,1550,1472,ink)
    for i,r in enumerate(roles):
        cx = 248+i*368
        b.dot(BLOCK,"角色索引","角色底色",cx,1792,148,148,r["color"])
        character(b,i,cx-178,1609,356)
        b.text(COPY,"角色索引",cx,2023,r["name"],42,ink,CNB,335,"center")
        b.text(COPY,"角色索引",cx,2074,f"0{i+1}   /   "+r["en"],25,ink,EN,325,"center")

    # 02. Profiles and two poses
    b = page(2,ink,paper)
    heading(b,ink)
    b.image(PHOTO,"角色合照","比例与材质",d["family"],64,351,1472,982)
    rule(b,64,1387,1472,ink)
    rule(b,64,1758,1472,ink)
    b.box(ART,"分栏线","竖线",799,1387,3,711,ink)
    for i,r in enumerate(roles):
        x=64+(i%2)*770
        y=1393+(i//2)*371
        g="档案 · "+r["name"]
        b.box(BLOCK,g,"角色色",x,y+45,93,47,r["color"])
        b.text(COPY,g,x+108,y+81,"0"+str(i+1)+"   /   "+r["en"],27,ink,EN,263)
        b.text(HEAD,g,x,y+168,r["name"],62,ink,CNB,225)
        b.text(COPY,g,x,y+230,r["job"],31,ink,CNB,220)
        b.text(COPY,g,x,y+300,r["detail"],26,ink,CN,680)
        # Leave the full height of the English name clear, even for edge-to-edge PNGs.
        character(b,i,x+253,y+98,166,False,"常态")
        character(b,i,x+459,y+33,235,True,"动作")

    # 03. Four beats and two coordinated poster series
    b = page(3,paper,ink)
    heading(b,paper)
    rule(b,65,447,1470,paper,3)
    for i,r in enumerate(roles):
        x=64+373*i
        g="节点 · "+r["name"]
        b.dot(ART,g,"节点",x+19,449,17,17,r["color"])
        b.text(COPY,g,x+3,414,r["time"],49,paper,DISPLAY,325)
        b.text(COPY,g,x,529,r["beat"],40,paper,CNB,340)
        b.text(COPY,g,x,583,r["line"],25,paper,CN,345)
    for row in range(2):
        y=726+row*704
        title,subtitle = d["series"][row]
        b.text(COPY,title,64,y-32,title,31,paper,CNB,720)
        b.text(COPY,title,1536,y-32,subtitle,25,paper,EN,720,"right")
        for i,r in enumerate(roles):
            x=64+373*i
            g=title+" · "+r["name"]
            start=len(b.items)
            bg,fg=(r["color"],ink) if not row else (paper,ink)
            b.box(BLOCK,g,"海报底纸",x,y,353,592,bg)
            if row:
                b.box(ART,g,"内框",x+17,y+17,319,558,"none",stroke=fg,sw=3)
                b.dot(ART,g,"角色色",x+176,y+249,130,166,r["color"])
                b.text(HEAD,g,x+176,y+491,r["beat"],47,fg,CNB,286,"center")
                b.text(COPY,g,x+176,y+543,d["english"]+"    /    0"+str(i+1),21,fg,EN,274,"center")
                character(b,i,x+20,y+99,313,True,"动作海报")
            else:
                b.text(HEAD,g,x+176,y+105,r["en"],80,fg,DISPLAY,314,"center")
                b.dot(ART,g,"圆形衬底",x+176,y+316,146,146,paper)
                character(b,i,x+8,y+145,337,False,"角色海报")
                b.text(COPY,g,x+22,y+551,r["name"],36,fg,CNB,197)
                b.text(COPY,g,x+328,y+552,f"/ 0{i+1}",35,fg,EN,100,"right")
            if poster_detail:
                poster_detail(b,g,row,i,x,y)
            b.collect(start,g,x,y,353,592)
    for i,c in enumerate([r["color"] for r in roles]):
        b.box(ART,"色序","角色色",64+i*368,2081,368,17,c)

    # 04. Material and spatial applications
    b = page(4,ink,paper)
    heading(b,ink)
    for j,key in enumerate(("product","space")):
        y=374+867*j
        x=64 if j==0 else 457
        tx=1192 if j==0 else 64
        g=d["applications"][j]
        b.image(PHOTO,g["title"],"概念效果图",d[key],x,y,1079,720)
        b.text(HEAD,g["title"],tx,y+92,"0"+str(j+1),102,accent,DISPLAY)
        b.text(COPY,g["title"],tx,y+167,g["en"],27,ink,EN,340)
        rule(b,tx,y+206,344,ink,3)
        b.text(HEAD,g["title"],tx,y+300,g["title"],54,ink,CNB,344)
        for n,line in enumerate(g["lines"]):
            b.text(COPY,g["title"],tx,y+378+n*50,line,29,ink,CN,343)
        character(b,j,tx+156,y+519,190,True,"应用图标")
        b.text(COPY,g["title"],tx,y+694,g["status"],23,ink,CNB,159)
    rule(b,64,1161,1472,ink)
    for i,r in enumerate(roles):
        x=64+i*373
        b.box(BLOCK,"标准色",r["color"],x,2028,76,56,r["color"])
        b.text(COPY,"标准色",x+100,2068,r["color"],28,ink,EN)
    return p


def main():
    ap=argparse.ArgumentParser(description="Build four editable IP boards into a fresh directory")
    ap.add_argument("manifest",type=Path)
    ap.add_argument("destination",type=Path)
    export_args(ap)
    a=ap.parse_args()
    d=json.loads(a.manifest.read_text(encoding="utf-8-sig"))
    for key,n in (("intro",2),("sections",4),("series",2),("applications",2)):
        if len(d[key])!=n:
            ap.error(f"{key}: expected {n} entries")
    for app in d["applications"]:
        if len(app["lines"])>3:
            ap.error("At most 3 lines per application")
    p=compose(d,a.manifest.parent)
    p.export(a.destination,previews=not a.skip_browser,ai=a.ai,video=not a.no_video,overlay=a.overlay)


if __name__=="__main__":
    main()
