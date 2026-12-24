"""云朵放映社的双主角立绘，局部坐标使用 200 见方的母版。"""
from math import cos, sin, pi
from boards import CAST

__all__ = ["draw"]

_INK = "#372237"
_PAPER = "#FFF7DC"
_LILAC = "#D0ADFF"
_RED = "#FF5344"
_GOLD = "#FFCB36"
_NAVY = "#27447B"
_PEACH = "#FFD0AA"
_EYE = "#2F1E29"
_PINK = "#FF867F"
_WHITE = "#FFFEF8"


def _curve(*segs):
    """起点后依次接受线段、二次或三次贝塞尔段。"""
    path = [segs[0]]
    for segment in segs[1:]:
        x, y = path[-1]
        if len(segment) == 2:
            path.append(segment)
            continue
        a, b, u, v = segment[:4]
        for j in range(1, 10):
            t = j / 9
            z = 1-t
            if len(segment) == 4:
                path.append((x*z*z+2*a*z*t+u*t*t, y*z*z+2*b*z*t+v*t*t))
            else:
                p, q = segment[4:]
                path.append((x*z**3+3*a*z*z*t+3*u*z*t*t+p*t**3,
                             y*z**3+3*b*z*z*t+3*v*z*t*t+q*t**3))
    return path


class _Ink:
    def __init__(self, b, group, x, y, size, crop):
        self.b, self.g, self.k = b, group, size/200
        self.x, self.y = x, y+self.k*(30 if crop else 0)

    def ellipse(self, name, x, y, w, h, fill, stroke=_INK, sw=2):
        k = self.k
        self.b.dot(CAST,self.g,name,self.x+k*x,self.y+k*y,k*w,k*h,fill,stroke,k*sw)

    def rect(self, name, x, y, w, h, fill, radius=1, stroke=_INK, sw=2):
        k = self.k
        self.b.box(CAST,self.g,name,self.x+k*x,self.y+k*y,w*k,h*k,fill,k*radius,stroke,sw*k)

    def shape(self, name, path, fill, stroke=_INK, sw=2, close=True):
        self.b.poly(CAST,self.g,name,[(self.x+self.k*x,self.y+self.k*y) for x,y in path],
                    fill,stroke,sw*self.k,close)

    def line(self, name, path, color=_INK, sw=2):
        self.shape(name,path,"none",color,sw,False)

    def star(self, name, cx, cy, r, color=_GOLD, sw=1.4):
        def point(j):
            t = j*pi/5-pi/2
            h = r if j%2 == 0 else r*.47
            return (cx+h*cos(t), cy+h*sin(t))
        self.shape(name,[point(i) for i in range(10)],color,_INK if sw else "none",sw)


def _ear(c, sign, side=False):
    def flip(path):
        return [(100+(u-100)*sign+(74 if side else 0),v-3 if side else v) for u,v in path]
    c.shape("羊耳",flip(_curve((150,77),(165,78,184,88,194,98),(183,111,157,111,148,98))),_PEACH)
    c.shape("耳内",flip(_curve((155,88),(170,88,182,98),(167,103,154,98))),_PINK,"none")


def _horn(c, berry, sign, side=False, back=False):
    def project(path):
        dx = -59 if side else 0
        return [(100+(u-100)*sign+dx-(13*sign if berry else 0),v-(6 if berry else 0)) for u,v in path]
    if berry:
        pts=_curve((140,50),(139,38,145,23,154,17),(157,19,168,39,161,56),(149,58,140,50))
        c.shape("短金角",project(pts),_GOLD)
        c.line("金角横纹",project(_curve((146,29),(153,34,160,31))),"#B46624",2)
        c.line("金角环纹",project(_curve((142,39),(151,44,162,40))),"#B46624",2)
    else:
        pts=_curve((136,50),(145,19,182,24,182,53),(182,77,147,81,147,57),
                   (147,49,143,48,136,50))
        c.shape("焦糖色卷角",project(pts),"#D29B65")
        c.line("卷角横纹",project(_curve((164,32),(159,34,158,43))),"#965439",2.1)
        c.line("卷角弧纹",project(_curve((177,40),(171,40,168,45))),"#965439",2.1)
        c.line("卷角旋纹",project(_curve((148,56),(151,39,176,41,174,56),(173,67,157,68,157,58),(157,53,163,51,165,56))),"#914B35",2.4)


def _cap(c, side=False, back=False):
    mirror = (lambda pts:[(200-u,v) for u,v in pts]) if back else (lambda pts:pts)
    c.rect("帽顶小梗",81 if not back else 111,6,8,13,_RED,4)
    c.shape("珊瑚贝雷帽",mirror(_curve((48,39),(36,22,73,7,107,11),(133,13,140,30,131,33),
                 (105,37,83,50,58,46),(51,44,48,39))),_RED)
    c.shape("帽檐",mirror(_curve((50,40),(70,40,100,30,126,31),(128,37),
                                  (111,36,69,53,54,46))),"#D52B39",_INK,1.5)
    c.line("贝雷帽亮边",mirror(_curve((55,30),(63,21,77,19))),"#FFAF82",3.5)
    if not back:
        c.star("帽徽",78 if side else 100,24,11)


def _expression(c, berry, mood):
    for sign in (-1,1):
        x = 100+sign*23
        c.ellipse("腮红",100+sign*35,100,10.5,6,_PINK,"none")
        if mood==0:
            c.line("开怀笑眼",_curve((x-7,92),(x,80,x+7,92)),_EYE,3.9)
        elif mood==2:
            c.line("困倦眼皮",_curve((x-7,88),(x,95,x+7,88)),_EYE,3.5)
        elif mood==5 and sign==1:
            c.line("得意眨眼",[(x+7,84),(x-5,90),(x+7,93)],_EYE,3.2)
        elif mood==4:
            c.ellipse("期待星眸",x,89,9,10,_EYE,"none")
            c.star("星光",x,89,6,_GOLD,0)
        else:
            r=8.5 if mood in (1,3) else 7.1
            c.ellipse("黑亮豆眼",x,89,r,r+2,_EYE,"none")
            c.ellipse("眼中高光",x-1.8,86,2.1,2.1,_WHITE,"none")
            if mood==3:
                c.line("委屈眉毛",[(x-5,78-sign*2),(x+5,78+sign*2)],_INK,2)
                c.ellipse("泪珠",x+sign*4,99,3.2,4.7,"#9AF1FF",_INK,1)
            elif berry:
                c.line("睫毛",[(x+3*sign,86),(x+8*sign,82)],_EYE,2)
    c.shape("三角鼻尖",[(96,93),(104,93),(100,97)],"#AE442C","none")
    if mood in (0,-1,4):
        c.shape("开怀笑口",_curve((92,100),(101,102,108,100),(107,114,93,114,92,100)),_INK)
        c.ellipse("舌尖",100,106,5,3.5,_PINK,"none")
        c.line("笑纹",_curve((90,98),(97,103,100,97),(103,103,110,98)),_INK,2)
    elif mood in (1,2):
        c.ellipse("惊喜张口" if mood==1 else "呵欠",100,105,5,6.5,"#993042")
    elif mood==3:
        c.line("委屈嘴角",_curve((94,105),(100,99,106,105)),_INK,2.3)
    elif mood==5:
        c.line("微扬嘴角",_curve((94,102),(103,110,111,99)),_INK,2.8)
    else:
        c.line("微笑嘴角",_curve((92,99),(97,105,100,99),(104,105,108,99)),_INK,2.3)
    if mood==1:
        c.line("惊叹亮线",[(18,45),(10,30)],_RED,4)
        c.line("惊叹短线",[(15,53),(5,48)],_RED,4)
    elif mood==2:
        c.line("呼噜声",[(167,22),(176,22),(168,31),(177,31)],"#FFAE42",2.6)
        c.line("轻鼾",[(178,5),(192,5),(179,17),(193,17)],"#FFAE42",2.6)
    elif mood==4:
        c.star("期待闪光",11,74,8)
        c.star("期待星光",183,27,8)


def _face(c, berry, mood, side, back, look):
    main,shade=(_LILAC,"#A878DC") if berry else (_PAPER,"#E8BD85")
    for sign in [-1,1]:
        if not side:
            _ear(c,sign)
    if side:
        c.shape("侧面蓬松羊毛",_curve((63,117),(37,126,23,105,33,89),(14,76,23,47,43,49),
                (40,32,56,19,75,26),(80,11,109,10,120,22),(137,17,155,29,153,45),
                (175,45,182,67,164,78),(169,109,150,127,130,123),
                (120,134,100,134,93,125),(83,132,65,130,63,117)),main)
        c.shape("侧面脸颊",_curve((126,62),(146,62,162,71,162,83),(181,92,170,115,147,117),
                  (113,126,97,114,101,96),(104,78,111,71,126,62)),_PEACH)
        c.shape("侧面卷毛",_curve((111,80),(99,56,116,37,138,41),(167,42,181,64,164,74),
                     (157,80,146,78,142,71),(137,82,122,84,118,76),
                     (119,90,104,96,97,84)),main)
        c.ellipse("侧面眼睛",145,88,5.5,7.5,_EYE,"none")
        c.ellipse("眼中高光",144,85,1.8,1.8,_WHITE,"none")
        c.ellipse("侧面腮红",132,99,11,6,_PINK,"none")
        c.ellipse("侧面鼻子",166,94,4,2.5,"#C66550","none")
        c.line("笑脸",_curve((154,102),(160,107,168,102)),_INK,2.2)
        _ear(c,-1,True)
        _horn(c,berry,1,True)
    else:
        c.shape("卷毛外轮廓",_curve((99,23),(115,12,131,18,135,30),(154,23,166,42,160,53),
                (174,59,176,77,164,86),(179,107,158,123,145,119),
                (138,133,119,131,111,125),(103,136,87,132,81,125),
                (69,132,52,130,49,119),(25,118,24,96,35,85),
                (19,73,26,52,40,51),(33,35,51,20,66,29),
                (71,15,90,13,99,23)),main)
        if back:
            c.line("后脑卷纹",_curve((50,69),(61,79,75,71,75,61),(81,71,94,68,94,58)),shade,3)
            c.line("发梢层次",_curve((102,97),(104,105,122,108,126,95),(132,103,145,98,144,90)),shade,3)
        else:
            c.shape("桃色脸颊",_curve((100,56),(131,54,157,73,153,99),
                        (149,129,51,129,47,99),(43,73,69,54,100,56)),_PEACH)
            c.shape("卷卷刘海",_curve((41,78),(32,63,38,45,55,45),(67,34,125,26,149,48),
                    (167,49,171,71,156,83),(150,88,142,80,141,71),
                    (133,81,117,77,116,67),(110,80,91,80,85,67),
                    (77,79,66,80,58,72),(55,84,48,86,41,78)),main,"none")
            c.line("刘海边缘",_curve((41,78),(48,86,55,84,58,72),(66,80,77,79,85,67),
                    (91,80,110,80,116,67),(117,77,133,81,141,71),(142,80,150,88,156,83)),_INK,2)
            c.line("羊毛卷纹",_curve((62,57),(72,65,82,56,76,50)),shade,3)
            _expression(c,berry,mood)
    if not side:
        for sign in (-1,1):
            _horn(c,berry,sign)
    if not berry:
        _cap(c,side,back)
    if look==0:
        c.line("导演帽檐缝线",[(72,41),(106,35)],_GOLD,1.5)
    elif look==1:
        c.shape("钢笔发夹",[(117,54),(136,35),(141,40),(122,59),(114,62)],"#41D1BB")
        c.line("笔尖",[(115,61),(120,56)],_INK,1.8)
    elif look==2:
        c.ellipse("取景目镜",77,89,14,13,"none",_NAVY,3)
        c.line("镜链",_curve((64,93),(57,125,38,113)),_NAVY,1.6)
    elif look==3:
        c.line("耳机头梁",_curve((31,81),(21,6,179,6,169,81)),_INK,7.6)
        for u in (34,166):
            c.rect("耳机耳罩",u-10,73,20,32,_NAVY,8)
            c.rect("耳机亮条",u-2.5,78,5,21,_GOLD,2,"none")
    elif look==4:
        c.rect("头灯带",72,40,58,8,_NAVY,4)
        c.ellipse("头灯",101,44,11,11,_GOLD,_INK,1.6)
        c.ellipse("灯芯",101,44,6,6,_WHITE,"none")
    elif look==5:
        for u,v,hue in [(67,42,_RED),(81,48,_GOLD),(72,58,"#2AB799")]:
            c.ellipse("颜料发夹",u,v,5.5,5.5,hue,_INK,1)
    elif look==6:
        c.rect("放映镜框",61,77,32,25,"none",8,_NAVY,2.8)
        c.line("镜桥",_curve((93,89),(100,84,107,89)),_NAVY,2.4)
        c.rect("放映镜框",107,77,32,25,"none",8,_NAVY,2.8)
    elif look==7:
        c.rect("票根发卡",116,43,26,15,_GOLD,2)
        c.line("票根折线",[(135,44),(135,57)],_INK,1.4)
        c.star("验票星",125,50,5,_RED,0)
    elif look==8:
        c.rect("零食帽章",60,31,18,13,_WHITE,3)
        c.line("糖果条纹",[(65,32),(65,43)],_RED,3)
        c.line("糖果条纹",[(73,32),(73,43)],_RED,3)
    elif look==9:
        c.rect("立体眼镜架",56,77,88,25,_INK,6)
        c.rect("红色镜片",60,80,34,19,"#FF4E5B",3,"none")
        c.rect("蓝色镜片",106,80,34,19,"#37BAFF",3,"none")
        for u in (62,108):
            c.line("镜片反光",[(u+5,95),(u+12,84)],_WHITE,2.3)

def _costume(c, berry, side, back, look):
    shirt, bib = [
        (_RED,_NAVY), (_PAPER,"#7A3999"),("#8EDCCD","#225A6F"),("#49BDD0","#424685"),
        (_GOLD,"#4658A2"),("#FFEAE2","#E25372"),("#FF9871","#2C365B"),("#EE6785","#6A4798"),
        (_WHITE,_RED),("#FF83BC","#773699")
    ][look if look is not None else int(berry)]
    foot="#533037"
    if side:
        c.rect("远侧小腿",105,160,21,30,_PEACH,8)
        c.rect("远侧蹄子",105,181,24,11,foot,5)
        c.rect("近侧小腿",80,161,22,30,_PEACH,8)
        c.rect("近侧蹄子",80,181,26,11,foot,5)
        c.rect("侧身上衣",74,111,59,55,shirt,18)
        c.ellipse("卷毛短尾",73,154,11,10,_LILAC if berry else _PAPER)
        c.shape("裙摆" if berry else "短裤",[(78,141),(128,141),(141 if berry else 131,174),
                                            (65 if berry else 73,174)],bib)
        c.rect("背带",111,122,9,23,bib,2)
        c.ellipse("背带金扣",116,144,3,3,_GOLD,"none")
        if berry:
            c.line("包带",[(114,125),(85,153)],_GOLD,5)
            c.rect("邮差包",75,147,33,23,_GOLD,6)
            c.line("翻盖",_curve((76,151),(92,163,107,151)),_INK,1.6)
        c.rect("袖口",85,125,27,21,shirt,8)
        c.ellipse("前臂",99,147,10,11,_PEACH)
        c.ellipse("前蹄",99,155,9,7,foot)
        return
    for sign in (-1,1):
        cx=100+sign*21
        c.rect("小腿",cx-10,162,20,28,_PEACH,7)
        c.rect("蹄子",cx-11,181,22,11,foot,5)
    for sign in (-1,1):
        reach=look is not None and sign==(1 if look%2==0 else -1)
        yy=141 if reach else 152
        c.ellipse("短袖",100+sign*37,134,16,14,shirt)
        c.ellipse("手臂",100+sign*47,yy-4,10,13,_PEACH)
        c.ellipse("手蹄",100+sign*51,yy+4,9,8,foot)
    c.rect("上衣",63,112,74,51,shirt,18)
    for side in (0,1):
        c.rect("背带",75+side*41,121,9,24,bib,3)
    if berry:
        c.shape("百褶背带裙",_curve((69,144),(131,144),(139,155,146,172),
                            (133,184,119,173),(103,184,84,174),(68,183,54,172)),bib)
        c.line("裙褶左",[(83,151),(77,169)],"#EC9DEC",1.8)
        c.line("裙褶右",[(117,151),(123,169)],"#EC9DEC",1.8)
    else:
        c.shape("海军背带裤",_curve((66,142),(134,142),(138,171),(136,177,106,175),
                             (100,168),(94,175),(63,178,62,171)),bib)
        c.rect("前襟口袋" if not back else "后裤袋",89 if not back else 75,149,21,14,bib,5,_GOLD,1.4)
    for cx in (79,121):
        c.ellipse("背带扣",cx,143,4,4,_GOLD,_INK,1.2)
    if back:
        c.ellipse("卷毛短尾",100,158,12,11,_LILAC if berry else _PAPER)
    if berry:
        c.line("斜挎包肩带",[(77 if not back else 123,120),(123 if not back else 77,155)],_GOLD,5.5)
        xx=112 if not back else 56
        c.rect("柠黄色小包",xx,147,32,22,_GOLD,6)
        c.line("翻盖",_curve((xx+1,150),(xx+16,162,xx+31,150)),_INK,1.5)
        c.ellipse("包扣",xx+16,157,3,3,_WHITE,"none")


def _prop(c, look):
    if look==0:
        c.rect("场记板",116,132,44,26,_INK,2)
        c.shape("打板",[(115,133),(113,125),(154,114),(156,122)],_INK)
        for j in range(3):
            u=118+j*14
            c.line("打板条纹",[(u,125-j*4),(u+5,130-j*4)],_WHITE,5)
            c.line("场记条纹",[(u+6,134),(u+2,140)],_WHITE,5)
        c.line("分隔线",[(121,147),(154,147)],_WHITE,1.8)
    elif look==1:
        c.shape("剧本封皮",[(35,126),(73,129),(69,165),(32,161)],"#41D1BB")
        c.shape("台本内页",[(40,124),(76,127),(72,161),(36,158)],_WHITE)
        for j in range(3):
            c.line("台词",[(45-j,131+6*j),(69-j,133+6*j)],_NAVY,1.6)
        c.line("铅笔",[(61,154),(81,137)],_GOLD,5)
    elif look==2:
        c.rect("相机机顶",124,124,22,13,_NAVY,3)
        c.rect("相机机身",110,131,51,30,_INK,4)
        c.rect("快门",113,127,8,5,_RED)
        c.ellipse("金属镜圈",138,146,14,14,_WHITE)
        c.ellipse("光学镜片",138,146,10,10,_NAVY)
        c.ellipse("反光",135,142,3,3,"#A3F9FA","none")
    elif look==3:
        c.line("话筒柄",[(44,158),(21,115)],_INK,6)
        c.ellipse("麦克风",20,111,10,14,"#73E3F1")
        c.line("拾音栅",[(11,110),(28,110)],_INK,2)
        c.line("话筒线",_curve((44,158),(68,195,53,128,82,159)),_INK,2)
    elif look==4:
        c.rect("灯柄",144,136,10,29,_NAVY,3)
        c.shape("聚光灯",[(127,129),(162,122),(162,149),(127,144)],_NAVY)
        c.ellipse("灯面",161,136,7,14,_GOLD)
        for j in (-1,0,1):
            c.line("金色光线",[(171,135+j*9),(187,135+j*18)],"#F79000",4)
    elif look==5:
        c.ellipse("调色盘",55,147,25,18,"#FFE5B9")
        for x,y,col in [(42,143,_RED),(51,137,_NAVY),(63,138,_GOLD),(69,146,"#4EB58D")]:
            c.ellipse("颜料",x,y,4,4,col,"none")
        c.line("画笔",[(37,152),(20,117)],_INK,4)
        c.ellipse("笔尖",20,114,4.8,8,_RED)
    elif look==6:
        c.ellipse("电影胶片盘",143,142,23,23,_GOLD)
        c.ellipse("转轴",143,142,4,4,_RED)
        for j in range(5):
            angle=j*2*pi/5
            c.ellipse("盘孔",143+13*cos(angle),142+13*sin(angle),5,5,_INK,"none")
        c.line("胶片带",_curve((144,164),(158,168,173,159,184,170)),_INK,5)
    elif look==7:
        c.rect("票根",30,128,43,27,_GOLD,3)
        c.line("票根虚线",[(58,128),(58,155)],_INK,1.7)
        c.star("入场星",44,141,9,_RED)
        c.line("验票线",[(66,132),(66,151)],_INK,2.8)
    elif look==8:
        c.shape("爆米花",_curve((125,136),(118,128,129,119,135,123),(137,110,152,111,154,121),
                             (170,113,174,131,166,137)),_GOLD)
        c.shape("爆米花桶",[(122,131),(169,131),(161,168),(131,168)],_RED)
        for j in range(-1,2):
            c.line("奶白桶纹",[(146+j*13,132),(146+j*9,167)],_PAPER,6)
        c.rect("桶口",121,129,50,5,_WHITE,2)
    elif look==9:
        c.line("饮料吸管",[(40,133),(40,120),(31,113)],"#F14976",4)
        c.shape("汽水杯",[(27,132),(55,132),(51,164),(32,164)],"#49C2ED")
        c.rect("杯盖",25,128,32,6,_WHITE,2)
        c.star("星标",41,146,7,_GOLD)


def draw(b,g,kind,index,x,y,size):
    """在给定方框中画出指定编号的角色，不改动其它组。"""
    if not 0 <= index < {"view":6,"emoji":12,"look":10,"head":10}[kind] or size<=0:
        raise ValueError((kind,index,size))
    portrait=kind in ("head","emoji")
    berry=(index//3 if kind=="view" else index//6 if kind=="emoji" else index%2)
    side=kind=="view" and index%3==1
    back=kind=="view" and index%3==2
    look=index if kind in ("look","head") else None
    mood=index%6 if kind=="emoji" else [-1,4,5,-1,1,0,4,5,0,-1][index] if look is not None else -1
    c=_Ink(b,g,x,y,size,portrait)
    if not portrait:
        _costume(c,berry,side,back,look)
    _face(c,berry,mood,side,back,look)
    if look is not None and not portrait:
        _prop(c,look)
