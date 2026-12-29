
# Julypath photo card v2 (4:5, 1080x1350). Kinds: photo, number, quote.
import os, io, random, urllib.request, requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
FD='/tmp/jpfonts2'
_B='https://raw.githubusercontent.com/notofonts/notofonts.github.io/main/fonts/'
FONTS={'black':_B+'NotoSerifBengali/hinted/ttf/NotoSerifBengali-Black.ttf','bold':_B+'NotoSerifBengali/hinted/ttf/NotoSerifBengali-Bold.ttf','reg':_B+'NotoSerifBengali/hinted/ttf/NotoSerifBengali-Regular.ttf','lat':_B+'NotoSans/hinted/ttf/NotoSans-Black.ttf'}
def ensure_fonts():
    os.makedirs(FD,exist_ok=True)
    for k,u in FONTS.items():
        p=f'{FD}/{k}.ttf'
        if not os.path.exists(p) or os.path.getsize(p)<10000: open(p,'wb').write(urllib.request.urlopen(u,timeout=60).read())
def F(k,s): return ImageFont.truetype(f'{FD}/{k}.ttf',s,layout_engine=ImageFont.Layout.RAQM)
BN_DIG=str.maketrans('0123456789','০১২৩৪৫৬৭৮৯')
BN_MON=['জানুয়ারি','ফেব্রুয়ারি','মার্চ','এপ্রিল','মে','জুন','জুলাই','আগস্ট','সেপ্টেম্বর','অক্টোবর','নভেম্বর','ডিসেম্বর']
def bn_date(d): return f"{str(d.day).translate(BN_DIG)} {BN_MON[d.month-1]} {str(d.year).translate(BN_DIG)}"
def bn(s): return str(s).translate(BN_DIG)
W,H=1080,1350; RED=(214,24,32); YEL=(255,212,0); DARK=(8,8,12)
def tl(d,s,f): return d.textlength(s,font=f)
def ctext(d,y,s,f,fill): d.text(((W-tl(d,s,f))/2,y),s,font=f,fill=fill)
def tbox(im,xy,r,fill,outline=None,width=0):
    ov=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(ov).rounded_rectangle(xy,r,fill=fill,outline=outline,width=width); im.alpha_composite(ov)
def _pixabay(query):
    try:
        k=open('/mnt/files/.jp/pixabay_key').read().strip()
        r=requests.get('https://pixabay.com/api/',params={'key':k,'q':query,'image_type':'photo','orientation':'vertical','per_page':20,'safesearch':'true','min_height':1300},timeout=30).json()
        hits=r.get('hits',[])[:8]; random.shuffle(hits)
        for h in hits[:3]:
            try:
                im=Image.open(io.BytesIO(requests.get(h['largeImageURL'],timeout=60).content)).convert('RGB')
                return im,f"{h.get('user','')} / Pixabay"
            except Exception: continue
    except Exception: pass
    return None,None
def _unsplash(query):
    try:
        res,err=run_composio_tool('UNSPLASH_SEARCH_PHOTOS',{'query':query,'per_page':10,'orientation':'portrait','content_filter':'high'})
        items=(res or {}).get('data',{}).get('items') or (res or {}).get('data',{}).get('results') or []
        random.shuffle(items)
        for it in items[:4]:
            try:
                im=Image.open(io.BytesIO(requests.get(it['urls']['raw']+'&w=1300&q=85&fm=jpg',timeout=60).content)).convert('RGB')
                try: run_composio_tool('UNSPLASH_TRACK_PHOTO_DOWNLOAD',{'photo_id':it['id']})
                except Exception: pass
                return im,it['user']['name']+' / Unsplash'
            except Exception: continue
    except Exception: pass
    return None,None
def fetch_bg(query):
    """Symbolic background photo for non-person news: Pixabay and Unsplash (random order). Returns (image, 'photographer / Source')."""
    srcs=[_pixabay,_unsplash]; random.shuffle(srcs)
    for fn in srcs:
        im,who=fn(query)
        if im is not None: return im,who
    return None,None
def cover(src,top=0.4):
    sw,sh=src.size; s=max(W/sw,H/sh); src=src.resize((int(sw*s)+1,int(sh*s)+1),Image.LANCZOS)
    y=int((src.height-H)*top); x=(src.width-W)//2; return src.crop((x,y,x+W,y+H))
def grad(im,y0,y1,maxa=240):
    g=Image.new('L',(1,H))
    for y in range(H): g.putpixel((0,y),int(maxa*min(max((y-y0)/(y1-y0),0),1)**1.2))
    im.paste(Image.new('RGB',(W,H),DARK),(0,0),g.resize((W,H)))
def fallback_bg():
    im=Image.new('RGB',(W,H),(14,16,22)); d=ImageDraw.Draw(im)
    for gx in range(0,W,54): d.line([(gx,0),(gx,H)],fill=(22,25,33))
    for gy in range(0,H,54): d.line([(0,gy),(W,gy)],fill=(22,25,33))
    glow=Image.new('L',(W//4,H//4),0); ImageDraw.Draw(glow).ellipse([-40,20,180,240],fill=110)
    glow=glow.filter(ImageFilter.GaussianBlur(30)).resize((W,H)); return Image.composite(Image.new('RGB',(W,H),RED),im,glow)
def logo(d):
    d.rounded_rectangle([44,40,300,128],18,fill=RED)
    d.text((66,44),'জুলাইপথ',font=F('black',46),fill='white')
    f=F('lat',16); d.text((66+(190-tl(d,'JULYPATH',f))/2,104),'JULYPATH',font=f,fill=(255,225,225))
def pill(d,x_right,y,s,bg,fg,dot=False):
    f=F('black',40); w=tl(d,s,f); pad=26+(34 if dot else 0); x=x_right-(w+pad+26)
    d.rounded_rectangle([x,y,x+w+pad+26,y+74],37,fill=bg)
    if dot: d.ellipse([x+24,y+26,x+46,y+48],fill='white')
    d.text((x+pad,y+8),s,font=f,fill=fg)
def footer(im,date_bn):
    d=ImageDraw.Draw(im,'RGBA')
    d.rectangle([0,H-80,W,H],fill=(12,12,16)); d.rectangle([0,H-80,W,H-74],fill=RED)
    d.text((44,H-58),'julypath.com',font=F('lat',30),fill=(235,235,235))
    f=F('bold',32); d.text((W-44-tl(d,date_bn,f),H-64),date_bn,font=f,fill=YEL)
def credit_line(d,y,source,photographer):
    fr=F('reg',25)
    if source:
        room=W-88-(tl(d,'প্রতীকী ছবি: ',fr)+tl(d,photographer,F('lat',19))+30 if photographer else 0)
        fs_,ls=fit(d,'সূত্র: '+source,max(200,room),2,[25,23,21,19],'reg')
        for i,l in enumerate(ls): d.text((44,y-(len(ls)-1)*int(fs_.size*1.35)+i*int(fs_.size*1.35)),l,font=fs_,fill=(195,195,195))
    if photographer:
        s2=photographer; f2=F('lat',19); x=W-44-tl(d,s2,f2)
        d.text((x-tl(d,'প্রতীকী ছবি: ',fr),y),'প্রতীকী ছবি: ',font=fr,fill=(195,195,195)); d.text((x,y+6),s2,font=f2,fill=(195,195,195))
def wrap(d,text,f,maxw):
    out=[];cur=''
    for w in text.split():
        t=(cur+' '+w).strip()
        if tl(d,t,f)<=maxw or not cur: cur=t
        else: out.append(cur); cur=w
    if cur: out.append(cur)
    return out
def draw_lines(d,lines,x,y,f,highlight,colors=('white',),center=False):
    """Draw lines; words in `highlight` get a yellow box with dark text."""
    hl=set((highlight or '').split()); lh=int(f.size*1.32)
    for i,ln in enumerate(lines):
        xx=(W-tl(d,ln,f))/2 if center else x
        for j,w in enumerate(ln.split()):
            ww=tl(d,w,f)
            if w.strip('।,:') in hl or w in hl:
                hl_box(d,xx,y,w,f); d.text((xx,y),w,font=f,fill=(20,20,20))
            else: d.text((xx,y),w,font=f,fill=colors[i%len(colors)])
            xx+=ww+tl(d,' ',f)
        y+=lh
    return y
def fit(d,text,maxw,maxlines,sizes,weight='black'):
    """Largest size where every line fits maxw and there are at most maxlines; keeps shrinking below sizes[-1] if needed."""
    for s in list(sizes)+list(range(sizes[-1]-2,17,-2)):
        f=F(weight,s); ls=wrap(d,text,f,maxw)
        if len(ls)<=maxlines and all(tl(d,l,f)<=maxw for l in ls): return f,ls
    return f,ls
def hl_box(d,x,y,w,f):
    """Yellow highlight box sized from the real glyph bounds, so no part of the word sticks out."""
    b=d.textbbox((x,y),w,font=f); d.rounded_rectangle([min(b[0],x)-10,min(b[1]-8,y+8),max(b[2],x+tl(d,w,f))+10,max(b[3]+8,y+f.size*1.22)],14,fill=YEL)
def stat_boxes(im,y,stats):
    """Up to two stat boxes. Label (max 2 lines) and value shrink to stay inside; both boxes share one height. Returns (image height used)."""
    d=ImageDraw.Draw(im); st=stats[:2]; n=len(st); bw=(W-88-20*(n-1))//n; inner=bw-52; cols=[RED,(255,140,0)]
    L=[fit(d,str(l),inner,2,[34,32,30,28],'bold') for l,_ in st]; V=[fit(d,bn(v),inner,1,[64,58,52,46,40,34]) for _,v in st]
    lhs=[int(f.size*1.35) for f,_ in L]; lab_h=max(h*len(ls) for h,(_,ls) in zip(lhs,L)); val_h=max(int(f.size*1.35) for f,_ in V)
    bh=14+lab_h+val_h+18
    if y is None: return bh
    for j in range(n):
        x=44+j*(bw+20); tbox(im,[x,y,x+bw,y+bh],22,(0,0,0,175),cols[j],3); d=ImageDraw.Draw(im)
        f,ls=L[j]
        for i,l in enumerate(ls): d.text((x+26,y+14+i*lhs[j]),l,font=f,fill=(220,220,220))
        f,ls=V[j]; d.text((x+26,y+14+lab_h),ls[0],font=f,fill=cols[j])
    return bh

def load_person(slug,n=None):
    """Load a photo from the private library shamimsany/julypath-photos (people/<slug>/<n>.jpg). Returns PIL image or None."""
    import base64 as _b
    try:
        if n is None:
            r,e=run_composio_tool('GITHUB_GET_REPOSITORY_CONTENT',{'owner':'shamimsany','repo':'julypath-photos','path':f'people/{slug}'})
            items=(r or {}).get('data',{}); items=items.get('content',items) if isinstance(items,dict) else items
            files=sorted([i['name'] for i in items if isinstance(i,dict) and i.get('name','').lower().endswith(('.jpg','.png'))])
            if not files: return None
            name=files[0]
        else: name=f'{n}.jpg'
        r,e=run_composio_tool('GITHUB_GET_REPOSITORY_CONTENT',{'owner':'shamimsany','repo':'julypath-photos','path':f'people/{slug}/{name}'})
        d=(r or {}).get('data',{}); d=d.get('content',d) if isinstance(d.get('content',None),dict) else d
        c=d.get('content') if isinstance(d,dict) else None
        if not c: return None
        return Image.open(io.BytesIO(_b.b64decode(c))).convert('RGB')
    except Exception as ex:
        print('load_person failed',ex); return None
def _sharp_panel(src,w,h):
    sw,sh=src.size; s=max(w/sw,h/sh); im=src.resize((int(sw*s)+1,int(sh*s)+1),Image.LANCZOS)
    x=(im.width-w)//2; y=int((im.height-h)*0.15); im=im.crop((x,y,x+w,y+h)).filter(ImageFilter.UnsharpMask(2,70,2))
    m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w*2-1,h*2-1],60,fill=255); m=m.resize((w,h),Image.LANCZOS)
    o=Image.new('RGBA',(w,h)); o.paste(im,(0,0),m); return o
def _circle(src,size):
    w,h=src.size; s=min(w,h); im=src.crop(((w-s)//2,int((h-s)*0.1),(w-s)//2+s,int((h-s)*0.1)+s)).resize((size,size),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,70,2))
    m=Image.new('L',(size*3,size*3),0); ImageDraw.Draw(m).ellipse([0,0,size*3-1,size*3-1],fill=255); m=m.resize((size,size),Image.LANCZOS)
    o=Image.new('RGBA',(size,size)); o.paste(im,(0,0),m); return o
def make_card(kind,out_path,headline,category,date_bn,highlight=None,sub=None,source=None,bg_query=None,
              breaking=False,number=None,number_label=None,stats=None,quote=None,speaker=None,person=None,person_n=None):
    """kind: 'photo' | 'number' | 'quote'. Returns dict(path, photographer)."""
    ensure_fonts()
    if person and kind in ('quote','photo'):
        cut=load_cutout(person,person_n) if person_n else None
        if cut is None: cut=load_cutout(person)
        if cut is not None:
            if kind=='quote':
                return make_quote_side(out_path,quote or headline,speaker or '',sub,date_bn,category=category,source=source,cutout=cut)
            return make_photo_side(out_path,headline,category,date_bn,highlight=highlight,sub=sub,source=source,cutout=cut,breaking=breaking)
    pimg=load_person(person,person_n) if person else None
    photo,who=(None,None) if pimg else ((fetch_bg(bg_query) if bg_query else (None,None)))
    if kind=='photo':
        if pimg:
            im=ImageEnhance.Brightness(cover(pimg,0.2).filter(ImageFilter.GaussianBlur(25)),).enhance(0.45)
            im=Image.blend(im,Image.new('RGB',(W,H),(60,0,0)),0.25); grad(im,600,1000,245); im=im.convert('RGBA')
            im.alpha_composite(_sharp_panel(pimg,900,600),(90,150)); d=ImageDraw.Draw(im)
        else:
            im=cover(photo,0.35) if photo else fallback_bg()
            im=ImageEnhance.Brightness(im).enhance(0.92); grad(im,380,880,245); im=im.convert('RGBA'); d=ImageDraw.Draw(im)
        f,ls=fit(d,headline,W-88,(2 if pimg else 3),([80,72,64,58] if pimg else [96,88,80,72,64]))
        lh=int(f.size*1.32); y0=H-130-(len(ls)*lh)-(70 if sub else 0)
        tag_y=y0-100; d.rounded_rectangle([44,tag_y,44+tl(d,category,F('black',40))+(94 if breaking else 60),tag_y+74],37,fill=RED)
        if breaking: d.ellipse([68,tag_y+26,90,tag_y+48],fill='white')
        d.text((44+(60 if breaking else 30),tag_y+8),category,font=F('black',40),fill='white')
        y=draw_lines(d,ls,44,y0,f,highlight)
        if sub:
            fs_,sl=fit(d,sub,W-88,1,[40,36,32,28],'bold'); d.text((44,y+6),sl[0],font=fs_,fill=(215,215,215))
    elif kind=='number':
        im=cover(photo,0.3) if photo else fallback_bg()
        grad(im,260,700,250); im=im.convert('RGBA'); d=ImageDraw.Draw(im)
        pill(d,W-44,48,category,YEL,(20,20,20))
        # Reads in order: number, then label ("১৫ জনের প্রাণহানি"). Label sits beside the number, or under it if there is no room.
        num=bn(number); lab=(number_label or '').strip(); fb,_=fit(d,num.replace(' ','\u00a0'),W-88,1,list(range(240,38,-10)))
        nb=d.textbbox((0,0),num,font=fb); nh=nb[3]-nb[1]; lx=44+nb[2]-nb[0]+34; side=False; lf=None; ll=[]
        if lab:
            if W-44-lx>=240:
                lf,ll=fit(d,lab,W-44-lx,2,[84,78,72,66,60,56]); side=lf.size>=56 and len(ll)*lf.size*1.3<=nh+30
            if not side: lf,ll=fit(d,lab,W-88,2,[72,66,60,54,48])
        llh=int(lf.size*1.3) if lf else 0
        f,ls=fit(d,headline,W-88,2,[64,58,52])
        fs_,sl=fit(d,sub,W-88,2,[40,36,32],'bold') if sub and not stats else (None,[])
        head_h=nh+(0 if side or not lab else 16+llh*len(ll))+34+int(f.size*1.32)*len(ls)
        tail_h=(20+stat_boxes(im,None,stats)) if stats else (10+50*len(sl))
        top=max(150,min(490,H-155-head_h-tail_h))
        d.text((44-nb[0],top-nb[1]),num,font=fb,fill=YEL); y=top+nh
        if lab:
            if side:
                ly=y-lf.getmetrics()[0]-llh*(len(ll)-1)
                for i,l in enumerate(ll): d.text((lx,ly+i*llh),l,font=lf,fill='white')
            else:
                y+=16
                for l in ll: d.text((44,y),l,font=lf,fill='white'); y+=llh
        y=draw_lines(d,ls,44,y+34,f,highlight)
        if stats: stat_boxes(im,y+20,stats); d=ImageDraw.Draw(im)
        else:
            y+=10
            for l in sl: d.text((44,y),l,font=fs_,fill=(215,215,215)); y+=50
    else:
        base=pimg or photo or fallback_bg()
        im=cover(base,0.3).filter(ImageFilter.GaussianBlur(25 if pimg else (6 if photo else 0))); im=ImageEnhance.Brightness(im).enhance(0.4)
        im=Image.blend(im,Image.new('RGB',(W,H),(90,0,0)),0.3).convert('RGBA'); d=ImageDraw.Draw(im)
        pill(d,W-44,48,category,RED,(255,255,255))
        if pimg:
            d.ellipse([W/2-232,150-12,W/2+232,150+452],fill=YEL); im.alpha_composite(_circle(pimg,440),(int(W/2-220),150)); d=ImageDraw.Draw(im)
            d.text((40,500),'“',font=F('black',260),fill=RED)
            f,ls=fit(d,quote or headline,W-120,3,[84,76,68,60]); y=draw_lines(d,ls,60,650,f,highlight,center=True)
        else:
            d.text((50,230),'“',font=F('black',300),fill=RED)
            f,ls=fit(d,quote or headline,W-120,4,[92,84,76,68,60]); y=draw_lines(d,ls,60,520,f,highlight,center=True)
        if speaker: fs_,_l=fit(d,'— '+speaker,W-88,1,[50,46,42,38,34],'bold'); ctext(d,y+40,'— '+speaker,fs_,YEL)
        if sub: fs_,_l=fit(d,sub,W-88,1,[36,32,28,24],'reg'); ctext(d,y+110,sub,fs_,(220,220,220))
    d=ImageDraw.Draw(im); credit_line(d,H-128,source,who)
    logo(d); footer(im,date_bn)
    im.convert('RGB').save(out_path,'JPEG',quality=92)
    return {'path':out_path,'photographer':who}

def load_cutout(slug,n=None):
    """Background-removed PNG from the library: people/<slug>/cut-<n>.png (or the first cut-*.png)."""
    import base64 as _b
    try:
        if n is None:
            r,e=run_composio_tool('GITHUB_GET_REPOSITORY_CONTENT',{'owner':'shamimsany','repo':'julypath-photos','path':f'people/{slug}'})
            items=(r or {}).get('data',{}); items=items.get('content',items) if isinstance(items,dict) else items
            cuts=sorted([i['name'] for i in items if isinstance(i,dict) and i.get('name','').startswith('cut-')])
            if not cuts: return None
            name=cuts[0]
        else: name=f'cut-{n}.png'
        r,e=run_composio_tool('GITHUB_GET_REPOSITORY_CONTENT',{'owner':'shamimsany','repo':'julypath-photos','path':f'people/{slug}/{name}'})
        d=(r or {}).get('data',{}); d=d.get('content',d) if isinstance(d.get('content',None),dict) else d
        c=d.get('content') if isinstance(d,dict) else None
        if c: raw=_b.b64decode(c)
        else: raw=requests.get(d['download_url'],timeout=60).content
        return Image.open(io.BytesIO(raw)).convert('RGBA')
    except Exception as ex:
        print('load_cutout failed',ex); return None
def make_quote_side(out_path,quote,speaker,role,date_bn,category='বক্তব্য',source=None,cutout=None,person=None,person_n=None,yellow_from=None):
    """Quote card with a background-removed photo standing on the right (style approved 2026-12-11).
    yellow_from: index of the first word drawn in yellow (default: second sentence, or last ~40% of words)."""
    ensure_fonts()
    if cutout is None and person: cutout=load_cutout(person,person_n)
    TOP=800
    im=Image.new('RGB',(W,H),(244,242,238)); d=ImageDraw.Draw(im)
    for y in range(TOP):
        t=y/TOP; d.line([(0,y),(W,y)],fill=(int(120-80*t),int(12-6*t),int(22-12*t)))
    glow=Image.new('L',(W//4,H//4),0); ImageDraw.Draw(glow).ellipse([40,-60,230,90],fill=70)
    glow=glow.filter(ImageFilter.GaussianBlur(25)).resize((W,H)); mask=Image.new('L',(W,H),0); mask.paste(glow.crop((0,0,W,TOP)),(0,0))
    im=Image.composite(Image.new('RGB',(W,H),(200,40,50)),im,mask); d=ImageDraw.Draw(im)
    for yy in range(TOP+16,H-90,22):
        for xx in range(14,W,22): d.point((xx,yy),fill=(205,203,198))
    im=im.convert('RGBA'); d=ImageDraw.Draw(im)
    logo(d); pill(d,W-44,48,category,YEL,(20,20,20))
    d.text((52,120),'“',font=F('black',230),fill=(255,212,0,230))
    words=quote.split()
    if yellow_from is None:
        idx=[i for i,w in enumerate(words[:-1]) if w.endswith('।')]
        yellow_from=idx[0]+1 if idx else max(1,int(len(words)*0.6))
    # person
    edge=[W]*H
    if cutout is not None:
        bb=cutout.getbbox(); cutout=cutout.crop(bb)
        ph=920; pw=int(cutout.width*ph/cutout.height)
        if pw>640: pw=640; ph=int(cutout.height*pw/cutout.width)
        cp=cutout.resize((pw,ph),Image.LANCZOS); px=W-pw+10; py=H-80-ph
        al=cp.split()[3].load()
        for yy in range(ph):
            for xx in range(0,pw,4):
                if al[xx,yy]>100: edge[py+yy]=px+xx; break
    def room(y0,y1): return min(edge[max(0,int(y0)):min(H,int(y1))] or [W])-56-36
    for size in [80,74,68,62,56,50]:
        f=F('black',size); lh=int(size*1.3); lines=[]; cur=[]
        for i,w in enumerate(words):
            y=330+lh*len(lines); maxw=min(W-110,room(y,y+lh))
            t=' '.join(words[j] for j in cur+[i])
            if cur and d.textlength(t,font=f)>maxw: lines.append(cur); cur=[i]
            else: cur.append(i)
        if cur: lines.append(cur)
        if 330+lh*len(lines)<=TOP+40 and all(d.textlength(' '.join(words[j] for j in l),font=f)<=min(W-110,room(330+lh*i,330+lh*(i+1))) for i,l in enumerate(lines)): break
    y=330
    for ln in lines:
        x=56
        for i in ln:
            w=words[i]; d.text((x,y),w,font=f,fill=YEL if i>=yellow_from else (255,255,255)); x+=d.textlength(w+' ',font=f)
        y+=lh
    if cutout is not None:
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); a=cp.split()[3].point(lambda v:int(v*0.45))
        blk=Image.new('RGBA',cp.size,(0,0,0,255)); blk.putalpha(a); sh.paste(blk,(px-14,py+10),blk); sh=sh.filter(ImageFilter.GaussianBlur(10))
        im.alpha_composite(sh); im.alpha_composite(cp,(px,py)); d=ImageDraw.Draw(im)
    ny=max(TOP+60,y+40); s_='— '+speaker
    for fs in [46,42,38,34,30]:
        fn=F('black',fs); w=d.textlength(s_,font=fn)
        if 50+w+60<=50+room(ny,ny+fs+36)+56: break
    d.rounded_rectangle([50,ny,50+w+60,ny+fs+36],(fs+36)//2,fill=RED); d.text((80,ny+6),s_,font=fn,fill='white')
    if role:
        fr=F('bold',32); yy=ny+fs+54
        for l in wrap(d,role,fr,max(200,min(600,room(yy,yy+140)))): d.text((56,yy),l,font=fr,fill=(70,70,75)); yy+=44
    if source: d.text((56,H-128),'সূত্র: '+source,font=F('reg',25),fill=(110,110,115))
    footer(im,date_bn)
    im.convert('RGB').save(out_path,'JPEG',quality=92)
    return {'path':out_path}

def make_photo_side(out_path,headline,category,date_bn,highlight=None,sub=None,source=None,cutout=None,breaking=False):
    """News card with the person's background-removed photo standing full on the right (user's style, 2026-12-12).
    Headline sits on the left beside the person; no round frame."""
    ensure_fonts()
    im=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=(int(128-100*t),int(14-10*t),int(24-16*t)))
    glow=Image.new('L',(W//4,H//4),0); ImageDraw.Draw(glow).ellipse([120,40,300,260],fill=90)
    glow=glow.filter(ImageFilter.GaussianBlur(30)).resize((W,H))
    im=Image.composite(Image.new('RGB',(W,H),(220,50,60)),im,glow); d=ImageDraw.Draw(im)
    im=im.convert('RGBA'); d=ImageDraw.Draw(im)
    edge=[W]*H; cp=None
    if cutout is not None:
        bb=cutout.getbbox(); cutout=cutout.crop(bb)
        ph=1000; pw=int(cutout.width*ph/cutout.height)
        if pw>620: pw=620; ph=int(cutout.height*pw/cutout.width)
        cp=cutout.resize((pw,ph),Image.LANCZOS); px=W-pw+20; py=H-80-ph
        al=cp.split()[3].load()
        for yy in range(ph):
            for xx in range(0,pw,4):
                if al[xx,yy]>100: edge[py+yy]=px+xx; break
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); a=cp.split()[3].point(lambda v:int(v*0.5))
        blk=Image.new('RGBA',cp.size,(0,0,0,255)); blk.putalpha(a); sh.paste(blk,(px-18,py+12),blk); sh=sh.filter(ImageFilter.GaussianBlur(12))
        im.alpha_composite(sh); im.alpha_composite(cp,(px,py)); d=ImageDraw.Draw(im)
    def room(y0,y1): return max(320,min(edge[max(0,int(y0)):min(H,int(y1))] or [W])-44-40)
    logo(d)
    words=headline.split(); hl=set((highlight or '').split())
    for size in [92,84,76,70,64,58,52]:
        f=F('black',size); lh=int(size*1.3); lines=[]; cur=[]
        for w in words:
            y=420+lh*len(lines); maxw=room(y,y+lh)
            t=' '.join(cur+[w])
            if cur and d.textlength(t,font=f)>maxw: lines.append(cur); cur=[w]
            else: cur.append(w)
        if cur: lines.append(cur)
        if len(lines)<=5 and all(d.textlength(' '.join(l),font=f)<=room(420+lh*i,420+lh*(i+1)) for i,l in enumerate(lines)): break
    tag_y=300; tw=tl(d,category,F('black',40))+(94 if breaking else 60)
    d.rounded_rectangle([44,tag_y,44+tw,tag_y+74],37,fill=YEL if not breaking else RED)
    if breaking: d.ellipse([68,tag_y+26,90,tag_y+48],fill='white')
    d.text((44+(60 if breaking else 30),tag_y+8),category,font=F('black',40),fill=(20,20,20) if not breaking else 'white')
    y=420
    for ln in lines:
        x=44
        for w in ln:
            ww=d.textlength(w,font=f)
            if w.strip('।,:') in hl or w in hl:
                hl_box(d,x,y,w,f); d.text((x,y),w,font=f,fill=(20,20,20))
            else: d.text((x,y),w,font=f,fill='white')
            x+=ww+d.textlength(' ',font=f)
        y+=lh
    if sub:
        fr=F('bold',38); y+=14
        for l in wrap(d,sub,fr,room(y,y+120)): d.text((44,y),l,font=fr,fill=(225,225,225)); y+=50
    if source: d.text((44,H-128),'সূত্র: '+source,font=F('reg',25),fill=(200,200,200))
    footer(im,date_bn)
    im.convert('RGB').save(out_path,'JPEG',quality=92)
    return {'path':out_path,'photographer':None}

def make_padma_card(out_path,big,label,line1,line2,date_bn,source=None,bg_query='dry riverbed cracked earth'):
    """Campaign card 'শুকনো পদ্মার ডাক / ফারাক্কা লংমার্চ ২.০ / এক ফোঁটাও ছাড় নয়'.
    big: the big number (e.g. '১' or '৫'); label: under the number (e.g. 'দিন বাকি' or 'চুক্তিহীন দিন');
    line1/line2: two short fact lines (white, yellow)."""
    ensure_fonts()
    photo,who=fetch_bg(bg_query)
    im=cover(photo,0.5) if photo else fallback_bg()
    im=ImageEnhance.Color(im).enhance(0.55); im=ImageEnhance.Brightness(im).enhance(0.55)
    im=Image.blend(im,Image.new('RGB',(W,H),(70,40,10)),0.25); grad(im,650,1100,235); im=im.convert('RGBA'); d=ImageDraw.Draw(im)
    logo(d)
    # campaign title block
    tbox(im,[0,160,W,410],0,(0,0,0,150)); d=ImageDraw.Draw(im)
    ctext(d,168,'শুকনো পদ্মার ডাক',F('black',100),YEL)
    s2='ফারাক্কা লংমার্চ ২.০'; f2=F('black',54); w2=tl(d,s2,f2)
    d.rounded_rectangle([(W-w2)/2-34,300,(W+w2)/2+34,384],42,fill=RED); ctext(d,306,s2,f2,(255,255,255))
    # big number
    fb=F('black',330); bw=tl(d,big,fb); bb=d.textbbox((0,0),big,font=fb)
    fl=F('black',70); lw=tl(d,label,fl); tot=bw+30+lw
    while tot>W-88 and fl.size>36: fl=F('black',fl.size-4); lw=tl(d,label,fl); tot=bw+30+lw
    x0=(W-tot)/2; y0=470
    d.text((x0,y0-bb[1]+0),big,font=fb,fill=(255,255,255))
    d.text((x0+bw+30,y0+(bb[3]-bb[1])/2-50),label,font=fl,fill=YEL)
    y=y0+(bb[3]-bb[1])+50
    for ln,col in ((line1,(255,255,255)),(line2,YEL)):
        if not ln: continue
        f,ls=fit(d,ln,W-100,2,[54,50,46,42])
        for l in ls: ctext(d,y,l,f,col); y+=int(f.size*1.3)
        y+=10
    s3='এক ফোঁটাও ছাড় নয়'; f3=F('black',58); w3=tl(d,s3,f3)
    d.rounded_rectangle([(W-w3)/2-40,H-250,(W+w3)/2+40,H-162],44,fill=YEL); ctext(d,H-244,s3,f3,(20,20,20))
    credit_line(d,H-128,source,who)
    footer(im,date_bn)
    im.convert('RGB').save(out_path,'JPEG',quality=92)
    return {'path':out_path,'photographer':who}
