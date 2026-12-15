# -*- coding: utf-8 -*-
"""
动感影院宣传视频 V3（应用场景版）合成脚本
- 16:9 1280x720 草稿版（第一版），24fps，118s
- 素材：湖北十堰八个目录 + 精选案例图（image1-11）
- 应用场景段用精选图 Ken Burns + 叠化；十堰实证用真实素材；流程图/字幕程序化绘制
"""
import os, math, glob, subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

ROOT = r'G:\AI设计过程视频\湖北十堰'
CASEDIR = r'G:\workbuddy\_tmp\精选案例图'
OUTDIR = r'G:\workbuddy\output\动感影院宣传视频\成片'
os.makedirs(OUTDIR, exist_ok=True)
OUT = os.path.join(OUTDIR, '动感影院宣传片_V3_应用场景版_第一版.mp4')

W, H, FPS = 1280, 720, 24
TOTAL = 118.0

FONT = 'C:/Windows/Fonts/msyh.ttc'
FONTB = 'C:/Windows/Fonts/msyhbd.ttc'
_fcache = {}
def font(size, bold=False):
    key=(size,bold)
    if key not in _fcache:
        _fcache[key]=ImageFont.truetype(FONTB if bold else FONT, size)
    return _fcache[key]

def P(p): return os.path.join(ROOT, p)
def C(n): return os.path.join(CASEDIR, n)

# ---------- 素材加载 ----------
_img_cache = {}
def load_img(path, max_side=1600):
    key=(path,max_side)
    if key in _img_cache: return _img_cache[key].copy()
    im=Image.open(path).convert('RGB')
    if max(im.size)>max_side:
        im.thumbnail((max_side,max_side), Image.LANCZOS)
    _img_cache[key]=im
    return im.copy()

def cover(arr, w=W, h=H):
    """numpy BGR -> cover crop to w,h"""
    if arr is None: return np.zeros((h,w,3), np.uint8)
    ih,iw=arr.shape[:2]
    scale=max(w/iw,h/ih)
    nw,nh=int(iw*scale),int(ih*scale)
    r=cv2.resize(arr,(nw,nh),interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
    x=(nw-w)//2; y=(nh-h)//2
    return r[y:y+h, x:x+w]

def from_pil(im):
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)

def kenburns(path, t, dur, zoom_from=1.0, zoom_to=1.08, pan=0.0):
    im=load_img(path); iw,ih=im.size
    z=zoom_from+(zoom_to-zoom_from)*min(1.0,max(0.0,t/dur))
    cw,ch=iw/z,ih/z
    cx=iw/2 + pan*(iw-cw)*0.5*math.sin(math.pi*min(1.0,max(0.0,t/dur)))
    cy=ih/2
    x0=max(0,min(iw-cw,cx-cw/2)); y0=max(0,min(ih-ch,cy-ch/2))
    crop=im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch)))
    return cover(cv2.cvtColor(np.array(crop),cv2.COLOR_RGB2BGR))

class VideoSrc:
    def __init__(self, path, loop=True):
        self.path=path; self.cap=cv2.VideoCapture(path); self.loop=loop
        self.n=int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps=self.cap.get(cv2.CAP_PROP_FPS) or 30.0
        self.last=-1
    def frame(self, sec):
        idx=int(sec*self.fps)
        if self.loop: idx%=max(1,self.n)
        else: idx=min(self.n-1,max(0,idx))
        if idx!=self.last:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok,fr=self.cap.read()
            self._fr=fr if ok else np.zeros((720,1280,3),np.uint8)
            self.last=idx
        return cover(self._fr)
    def close(self): self.cap.release()

# ---------- 字幕绘制 ----------
def subtitle(frame, text, sub=None, y=None, size=34, bar=True):
    """在 frame(BGR) 上绘制底部字幕，text 主字幕，sub 小字/信息"""
    img=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
    d=ImageDraw.Draw(img,'RGBA')
    f=font(size,True); fs=font(max(18,size-10))
    lines=text.split('\n') if isinstance(text,str) else [str(x) for x in text]
    lh=size+10
    totalh=len(lines)*lh+(34 if sub else 0)
    base_y = y if y is not None else H-totalh-34
    if bar:
        d.rectangle([0,base_y-14,W,H], fill=(4,8,16,150))
        d.rectangle([0,base_y-14,6,H], fill=(80,200,255,220))
    for i,ln in enumerate(lines):
        bb=d.textbbox((0,0),ln,font=f)
        tw=bb[2]-bb[0]
        d.text(((W-tw)//2,base_y+i*lh),ln,font=f,fill=(255,255,255,255),stroke_width=2,stroke_fill=(0,0,0,220))
    if sub:
        subl=sub.split('\n') if isinstance(sub,str) else list(sub)
        yy=base_y+len(lines)*lh+2
        for ln in subl:
            bb=d.textbbox((0,0),ln,font=fs); tw=bb[2]-bb[0]
            d.text(((W-tw)//2,yy),ln,font=fs,fill=(180,215,240,235))
            yy+=fs.size+6
    return cv2.cvtColor(np.array(img),cv2.COLOR_RGB2BGR)

def label(frame, text, color=(80,200,255)):
    img=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(img,'RGBA')
    f=font(22,True)
    d.rounded_rectangle([26,24,26+int(d.textlength(text,font=f))+28,66],radius=8,fill=(6,14,26,170))
    d.text((40,33),text,font=f,fill=color+(255,))
    return cv2.cvtColor(np.array(img),cv2.COLOR_RGB2BGR)

def crossfade(a,b,p):
    p=min(1.0,max(0.0,p))
    return cv2.addWeighted(a,1-p,b,p,0)

def flash_white(frame, p):
    # p 0..1..0 handled by caller; p=1 white
    return cv2.addWeighted(frame,1-p,np.full_like(frame,255),p,0)

def dark_vignette(frame, strength=0.35):
    h,w=frame.shape[:2]
    yy,xx=np.mgrid[0:h,0:w]
    cx,cy=w/2,h/2
    r=np.sqrt(((xx-cx)/cx)**2+((yy-cy)/cy)**2)
    m=np.clip(1-strength*np.clip(r-0.4,0,1),0.5,1)
    m=m[...,None]
    return (frame*m).astype(np.uint8)

# ---------- 图形镜 ----------
NODES=['设计','三维结构设计','生产','建设施工','控制系统','调试与片源']
def flow_nodes(progress, all_on=False, title=None):
    img=Image.new('RGB',(W,H),(9,16,28))
    d=ImageDraw.Draw(img,'RGBA')
    f=font(40,True); fn=font(20,True)
    if title:
        d.text((W//2-d.textlength(title,font=f)//2,120),title,font=f,fill=(235,245,255,255))
    n=len(NODES); x0=110; x1=W-110; gap=(x1-x0)/(n-1); y=H//2+20
    d.line([(x0,y),(x1,y)],fill=(50,90,120,180),width=4)
    for i,name in enumerate(NODES):
        x=int(x0+i*gap)
        on = all_on or (progress>=(i+0.5)/n)
        col=(70,200,255) if on else (60,75,95)
        d.ellipse([x-16,y-16,x+16,y+16],fill=col+(255,),outline=(180,230,255,255) if on else None,width=3)
        if on: d.ellipse([x-26,y-26,x+26,y+26],outline=(70,200,255,90),width=6)
        tw=d.textlength(name,font=fn)
        # 两行显示长标签
        if tw>gap+10:
            d.text((x-d.textlength(name[:2],font=fn)//2,y+40),name[:2],font=fn,fill=(200,220,240,255))
            d.text((x-d.textlength(name[2:],font=fn)//2,y+66),name[2:],font=fn,fill=(200,220,240,255))
        else:
            d.text((x-tw/2,y+42),name,font=fn,fill=(200,220,240,255))
    return cv2.cvtColor(np.array(img),cv2.COLOR_RGB2BGR)

def value_cards(progress):
    img=Image.new('RGB',(W,H),(12,20,32)); d=ImageDraw.Draw(img,'RGBA')
    title='一体化交付三重价值'; f=font(44,True)
    d.text((W//2-d.textlength(title,font=f)//2,90),title,font=f,fill=(240,248,255,255))
    cards=[('01','单一对接窗口','六个环节，一个责任主体'),
           ('02','清晰责任边界','验收统一，问题不落在接口缝隙'),
           ('03','开馆即可运营','片源与动作同步一并交付')]
    for i,(no,h1,h2) in enumerate(cards):
        appear=min(1.0,max(0.0,(progress-i*0.28)*3.2))
        if appear<=0: continue
        y=int(210+i*150+(1-appear)*30)
        alpha=int(220*appear)
        d.rounded_rectangle([150,y,1130,y+122],radius=14,fill=(24,42,64,alpha),outline=(70,200,255,int(alpha*0.8)),width=2)
        d.text((180,y+18),no,font=font(38,True),fill=(80,210,255,alpha))
        d.text((260,y+20),h1,font=font(30,True),fill=(255,255,255,alpha))
        d.text((260,y+66),h2,font=font(22),fill=(180,210,235,alpha))
    return cv2.cvtColor(np.array(img),cv2.COLOR_RGB2BGR)

def title_card(lines, bg=(6,10,18)):
    img=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(img,'RGBA')
    if len(lines)==1:
        f=font(52,True); d.text((W//2-d.textlength(lines[0],font=f)//2,H//2-30),lines[0],font=f,fill=(245,250,255,255))
    else:
        f1=font(56,True); f2=font(28)
        d.text((W//2-d.textlength(lines[0],font=f1)//2,H//2-70),lines[0],font=f1,fill=(245,250,255,255))
        d.text((W//2-d.textlength(lines[1],font=f2)//2,H//2+10),lines[1],font=f2,fill=(140,190,225,255))
        d.line([(W//2-140,H//2-16),(W//2+140,H//2-16)],fill=(70,200,255,200),width=2)
    return cv2.cvtColor(np.array(img),cv2.COLOR_RGB2BGR)

def info_card(base, head, lines, accent=(80,200,255)):
    img=Image.fromarray(cv2.cvtColor(base,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(img,'RGBA')
    d.rounded_rectangle([120,150,W-120,470],radius=18,fill=(8,18,32,205),outline=accent+(200,),width=2)
    f=font(36,True)
    d.text((160,190),head,font=f,fill=accent+(255,))
    y=255
    for ln in lines:
        d.text((160,y),ln,font=font(26),fill=(225,238,248,255))
        y+=46
    return cv2.cvtColor(np.array(img),cv2.COLOR_RGB2BGR)

# ---------- 镜头定义 ----------
def build_shots():
    S=[]
    def add(t0,t1,fn): S.append((t0,t1,fn))
    v_done=VideoSrc(P(r'06动感球幕影院建成\建成后完整视频.mp4'))
    v_ctrl=VideoSrc(P(r'05后台控制\后台控制机房.mp4'))
    v_move=VideoSrc(P(r'04建设过程中\IMG_0438.MOV'))
    v_grow=VideoSrc(P(r'03三维设计结构图\生成场景视频图片\安装生长_稳定屏体_无吊机.mp4'))
    v_tune=VideoSrc(P(r'08影片动作调试\277ef118d4739f444a51a5077dc79cc7.mp4'))
    v_film1=VideoSrc(P(r'07多部影片播放内容\031364ca1f06b79fdf02e61d324ab9d4.mp4'))
    v_film2=VideoSrc(P(r'07多部影片播放内容\1ee3113fbe2181137a482d253a37221b.mp4'))

    # S01 0-5 建成冷开场
    def s01(t,d):
        fr=v_done.frame(19+t*0.8)
        z=1.0+0.06*(t/d)
        h,w=fr.shape[:2]; crop=cv2.getRectSubPix(fr,(int(w/z),int(h/z)),(w/2,h/2))
        fr=cv2.resize(crop,(W,H))
        return subtitle(fr,'一座动感球幕影院，从一张图纸开始。')
    add(0,5,s01)

    # S02 5-10 三组快切
    s02imgs=[P('06动感球幕影院建成/微信图片_20260730131627_35_99.jpg'),
             P('06动感球幕影院建成/动感坐椅.jpg'),
             P('06动感球幕影院建成/微信图片_20260730131634_38_99.jpg')]
    def s02(t,d):
        k=min(2,int(t/(d/3))); local=t-k*(d/3)
        fr=kenburns(s02imgs[k],local,d/3,1.0,1.07,pan=0.3)
        subs=['Φ12 米级球幕','40 座动感座椅','全包裹沉浸视听']
        return subtitle(fr,'建成实景',sub=subs[k],y=H-150)
    S.append((5,10,s02))

    # S03 天文馆
    def s03(t,d):
        half=d/2
        if t<half:
            fr=kenburns(C('image1.jpg'),t,half,1.0,1.06,pan=-0.3)
            fr=subtitle(fr,'Dorrance DOME 穹顶剧场',sub='天文馆 / 天象厅｜暖色穹顶满场仰视')
        else:
            fr=kenburns(C('image2.jpg'),t-half,half,1.02,1.08,pan=0.3)
            fr=subtitle(fr,'迈索尔 COSMOS 天文馆',sub='天文馆 / 天象厅｜蓝紫星空穹顶')
        return label(fr,'应用场景 01 ｜ 天文馆 / 天象厅')
    S.append((10,18,s03))

    # S04 飞行影院/文旅
    imgs4=[C('image3.jpg'),C('image7.jpg'),C('image8.jpg')]
    names4=[('张家界 圣境武陵穹顶剧场','飞行影院｜悬挂动感座椅'),
            ('济宁南阳古镇 · 飞跃大运河','文旅度假｜球幕与动感座椅'),
            ('十堰四四厢遇 球幕影院','文旅度假｜彩色球幕与观众剪影')]
    def s04(t,d):
        k=min(2,int(t/(d/3))); local=t-k*(d/3)
        fr=kenburns(imgs4[k],local,d/3,1.0,1.07,pan=0.3 if k%2 else -0.3)
        fr=subtitle(fr,names4[k][0],sub=names4[k][1])
        return label(fr,'应用场景 02 ｜ 飞行影院 / 文旅')
    S.append((18,26,s04))

    # S05 文博/科普/透声
    imgs5=[C('image9.jpg'),C('image10.jpg'),C('image6.jpg')]
    names5=[('湖南博物院 · 马王堆球幕','文博展示｜紫金星云穹顶内壁'),
            ('西交利物浦大学 球幕影院','科普教室｜整排座席俯瞰球幕'),
            ('中润光电 透声内球幕','透声内球幕｜淡青球面与满场座椅')]
    def s05(t,d):
        k=min(2,int(t/(d/3))); local=t-k*(d/3)
        fr=kenburns(imgs5[k],local,d/3,1.0,1.07,pan=-0.3 if k%2 else 0.3)
        fr=subtitle(fr,names5[k][0],sub=names5[k][1])
        return label(fr,'应用场景 03 ｜ 文博 / 科普 / 透声')
    S.append((26,34,s05))

    # S06 六节点流程
    def s06(t,d):
        fr=flow_nodes(t/d,title='六个环节 · 一个责任主体')
        return subtitle(fr,'设计→结构→生产→施工→控制→调试',y=H-120,bar=False)
    S.append((34,40,s06))

    # S07 实证项目（老厂房 -> 白闪 -> 三维）
    old_path=P(r'04建设过程中\微信图片_20260730131607_26_99.jpg')
    model_path=P(r'03三维设计结构图\Enscape_2026-11-16-15-50-19_场景号11.png')
    def s07(t,d):
        if t<3.0:
            fr=kenburns(old_path,t,3.0,1.0,1.06)
            fr=info_card(fr,'实证项目 ｜ 湖北十堰 · 四四厢遇',
                         ['东风44厂老厂房改造','2025.05 设计 → 2025.12 建成运营'])
        elif t<3.6:
            a=kenburns(old_path,3.0,3.0,1.0,1.06)
            b=kenburns(model_path,0,3.0,1.0,1.04)
            fr=crossfade(a,b,(t-3.0)/0.6)
            fr=flash_white(fr,math.sin(math.pi*min(1,(t-3.0)/0.6))*0.7)
        else:
            fr=kenburns(model_path,t-3.6,d-3.6,1.02,1.06)
        return subtitle(fr,'在东风老厂房里，一座球幕影院从无到有。',y=H-100)
    S.append((40,46,s07))

    # S08 设计
    design_imgs=[P(r'01设计方案\设计效果图\20250527p3.png'),
                 P(r'01设计方案\设计效果图\20250527p4.png'),
                 P(r'01设计方案\设计效果图\20250527p1.png')]
    def s08(t,d):
        k=min(2,int(t/(d/3))); local=t-k*(d/3)
        fr=kenburns(design_imgs[k],local,d/3,1.0,1.05,pan=0.4)
        return subtitle(fr,'环节 01 ｜ 设计',sub='球冠弧面 · 座席布局 · 设备机位｜方案不外包，落地才有依据')
    S.append((46,52,s08))

    # S09 三维结构
    sc=[P(f'03三维设计结构图\\Enscape_2026-11-16-15-50-19_场景号{i}.png') for i in [1,3,5,7,11,12]]
    def s09(t,d):
        seg=d/len(sc); k=min(len(sc)-1,int(t/seg)); local=t-k*seg
        fr=kenburns(sc[k],local,seg,1.0,1.05,pan=0.2)
        return subtitle(fr,'环节 02 ｜ 三维结构设计',sub='先验证，再施工｜结构验证在模型里完成，现场只做落地')
    S.append((52,58,s09))

    # S10 生产
    prod=[P(r'02设备生产车间\模组设计及加工2.jpg'),P(r'02设备生产车间\模组设计及加工3.jpg'),
          P(r'02设备生产车间\模组设计及加工4.jpg'),
          P(r'02设备生产车间\adbc14f4-6025-47bf-bfa0-9052a5dbc3f6.png')]
    def s10(t,d):
        seg=d/len(prod); k=min(len(prod)-1,int(t/seg)); local=t-k*seg
        fr=kenburns(prod[k],local,seg,1.0,1.06,pan=0.3)
        return subtitle(fr,'环节 03 ｜ 生产',sub='异形模组 · 自有车间｜生产环节自主可控')
    S.append((58,64,s10))

    # S11 施工
    src_material=VideoSrc(P(r'04建设过程中\IMG_0438.MOV'))
    def s11(t,d):
        if t<2.0:
            fr=kenburns(P(r'04建设过程中\材料运输.JPG'),t,2.0,1.0,1.06)
        elif t<3.2:
            fr=kenburns(P(r'04建设过程中\IMG_0418.JPG'),t-2.0,1.2,1.0,1.05)
        else:
            fr=src_material.frame((t-3.2)*1.5)
        return subtitle(fr,'环节 04 ｜ 建设施工',sub='老厂房里的现场贯通｜钢构吊装 · 屏体安装')
    S.append((64,70,s11))

    # S12 安装生长（完整 6.6s 拖到 8s）
    src_install=VideoSrc(P(r'03三维设计结构图\生成场景视频图片\安装生长_稳定屏体_无吊机.mp4'))
    def s12(t,d):
        fr=src_install.frame(t*0.82)
        fr=subtitle(fr,'内球模组逐排安装 · 网孔透声面',sub='施工示意（基于本项目结构）｜模组逐排贴上内壁，完成面从无到有')
        return label(fr,'环节 04 ｜ 安装示意',color=(255,200,110))
    S.append((70,78,s12))

    # S13 控制
    def s13(t,d):
        if t<3.6:
            fr=v_ctrl.frame(t)
            sub='片源、座椅、声光电，一张屏统管全馆'
        else:
            fr=kenburns(P(r'04建设过程中\多维声.png'),t-3.6,d-3.6,1.0,1.05)
            sub='屏后音箱阵列 · 声画方位对应'
        return subtitle(fr,'环节 05 ｜ 控制系统',sub=sub)
    S.append((78,84,s13))

    # S14 调试与片源
    dbg=sorted(glob.glob(P(r'08影片动作调试\*.mp4')))[:3]
    films=sorted(glob.glob(P(r'07多部影片播放内容\*.mp4')))[5:10]
    src_dbg=[VideoSrc(x) for x in dbg]; src_films=[VideoSrc(x) for x in films]
    def s14(t,d):
        if t<3.5:
            seg=3.5/len(src_dbg); k=min(len(src_dbg)-1,int(t/seg)); local=t-k*seg
            fr=src_dbg[k].frame(local+0.5)
            sub='影片动作与座椅逐段同步'
        else:
            seg=(d-3.5)/len(src_films); k=min(len(src_films)-1,int((t-3.5)/seg)); local=(t-3.5)-k*seg
            fr=src_films[k].frame(local+0.5)
            sub='多题材片源适配 · 开馆即可放映'
        return subtitle(fr,'环节 06 ｜ 调试与片源',sub=sub)
    S.append((84,91,s14))

    # S15 建成结果
    src_built=VideoSrc(P(r'06动感球幕影院建成\建成后完整视频.mp4'))
    def s15(t,d):
        fr=src_built.frame(20+t*0.7)
        if t>4.5: fr=crossfade(fr,kenburns(P(r'06动感球幕影院建成\微信图片_20260730131612_28_99.jpg'),t-4.5,1.5,1.0,1.03),min(1,(t-4.5)/1.0))
        return subtitle(fr,'交付的不是一堆设备，是能直接运营的影院。',
                        sub='2025.12 建成并投入运营｜政府报道：球幕成像 + 全包裹观影环境 + 动感座椅')
    S.append((91,97,s15))

    # S16 结果佐证信息卡（不伪造报道截图，使用文字卡）
    def s16(t,d):
        base=kenburns(P(r'06动感球幕影院建成\微信图片_20260730131634_38_99.jpg'),t,d,1.0,1.04)
        fr=info_card(base,'2025.12 建成并投入运营',
                     ['十堰市政府报道要点','· 球幕成像','· 全包裹观影环境','· 动感座椅'])
        return subtitle(fr,'交付的是能直接运营的影院',y=H-110)
    S.append((97,102,s16))

    # S17 三重价值
    def s17(t,d):
        return subtitle(value_cards(t/d),'六个环节，一个责任主体，验收统一，问题不落在接口缝隙。',y=H-92)
    S.append((102,110,s17))

    # S18 六节点全亮
    def s18(t,d):
        fr=flow_nodes(1.0,all_on=True,title='从蓝图到运营 · 全程统筹交付')
        return subtitle(fr,'设计 · 三维结构设计 · 生产 · 建设施工 · 控制系统 · 调试与片源',y=H-96,bar=False)
    S.append((110,114,s18))

    # S19 尾板
    def s19(t,d):
        return title_card_frame()
    def title_card_frame():
        return title_card(['上海普莲斯智能系统有限公司','动感球幕影院 · 全链自主交付'])
    S.append((114,118,s19))
    return S

def render():
    shots=build_shots()
    # 用 ffmpeg 管道编码，避免 cv2 mp4v 丢帧
    cmd=[FFMPEG,'-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),
         '-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','20',
         '-pix_fmt','yuv420p','-movflags','+faststart',OUT]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    total_frames=int(TOTAL*FPS); done=0
    for a,b,fn in shots:
        n=int(round((b-a)*FPS))
        for i in range(n):
            t=i/FPS
            try:
                fr=fn(t,b-a)
            except Exception as e:
                print('frame err',a,t,e); fr=np.zeros((H,W,3),np.uint8)
            if fr.shape[:2]!=(H,W):
                fr=cv2.resize(fr,(W,H))
            if fr.dtype!=np.uint8: fr=fr.astype(np.uint8)
            proc.stdin.write(fr.tobytes()); done+=1
            if done%480==0: print(f'{done}/{total_frames} frames, t={done/FPS:.1f}s')
    proc.stdin.close()
    err=proc.stderr.read().decode('utf-8','ignore')
    code=proc.wait()
    if code!=0: print('ffmpeg err:',err[-800:])
    print('done ->',OUT, os.path.getsize(OUT)/1024/1024,'MB')

if __name__=='__main__':
    render()
