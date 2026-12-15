"""Project unaltered PDF renders onto gently bowed sheets in the masthead."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageColor
from editions import check_samples, page
from identity import mark
from icons import icon
from printshop import BRAND, WEB, INK, PAPER, TEAL, SLATE, ACCENT, SOFT, Sheet, save_png

# File, upper left x/y, width, rise, left and right offsets at the foot,
# physical height, fore-edge thickness. The sheet closest to the viewer comes last.
BOOKS = [
    ('field-guide',          1346, 403, 174, 26, -16,-14,207, 3.4),
    ('the-library',          1260, 372, 226, 36, -28,-16,269, 5.1),
    ('measure',               1116,328,282,47,-39,-21,363,6.5),
    ('colour',                948, 300, 325, 56, -47,-24,439, 8.4),
    ('reduction',             724, 277, 387, 73, -60,-28,529,10.2),
]


def smooth(x):
    t = np.clip(x, 0, 1)
    return t*t*(3-2*t)


@lru_cache(3)
def landscape(width, inset=False):
    master = Image.open(BRAND/'illustration/reading-room.png').convert('RGB')
    h = round(width*master.height/master.width)
    im = master.resize((width,h), Image.Resampling.LANCZOS)
    # Extend the sky above the lantern without cutting off the overhanging limbs.
    edge = int(width*.018)
    extended = Image.new('RGB', im.size, PAPER)
    extended.paste(im,(0,edge))
    col = np.arange(width)/width
    opacity = smooth((col-.55)/.06) * smooth((.819-col)/.03)
    im = Image.composite(extended, im, Image.fromarray((opacity*255).astype('uint8')[None,:]).resize(im.size))
    yy,xx = np.mgrid[:h,:width].astype('float32')
    xx /= width
    yy /= h
    fade = smooth((xx-.008)/.36)*smooth((1-yy)/.227)*(smooth(yy/.126) if inset else 1)
    if inset:
        fade *= 1-(1-smooth((xx-.40)/.15))*(1-smooth((yy-.35)/.19))
    values = np.asarray(im).astype('float32')
    empty = np.array([248,247,244],dtype='float32')
    # Varied pressure in a single engraved impression. The speckle is applied
    # only to printed areas, keeping the untouched paper color constant.
    grain = np.random.default_rng(1021).normal(0,.081,xx.shape).astype('float32')
    density = fade*(.83+grain)*(.85+.22*smooth((xx-.24)/.42))
    colors = empty - (empty-values)*density[:,:,None]
    image = Image.fromarray(np.uint8(np.clip(colors+.5,0,255)))
    return image.quantize(192, dither=Image.Dither.NONE)


def projected_sheet(name,w,rise,sl,sr,h,s,depth):
    """Reverse projection with a slight curl. Source pixels stay in reading order."""
    raw = page(name)
    k = min(raw.width,round(s*w*1.5))
    raw = raw.resize((k, round(k*raw.height/raw.width)), Image.Resampling.LANCZOS)
    # A regular mesh samples one ruled surface. The boundary of the mapped
    # rectangle is sampled by the same transform used for the exposed edges.
    def point(u,v):
        x = u*w + v*(sl*(1-u)+sr*u) + (u-.52)*5*v*(1-v)
        y = rise*(1-u)+h*v+(rise+.046*w)*u*v + w*.011*np.sin(np.pi*u)*(1-1.24*v)
        return x*s,y*s

    def edge(units=24):
        t = np.linspace(0,1,units+1)
        return [point(i,0) for i in t]+[point(1,i) for i in t[1:]]+[
            point(i,1) for i in t[-2::-1]]+[point(0,i) for i in t[-2:0:-1]]

    margin = int(s*(depth+5))
    dx, dy = int(-s*min(sl,sr,0))+margin, margin
    size = int(s*w)+dx+margin, int(s*(h+rise+.06*w))+dy+margin
    # Invert the bilinear projection at each mesh boundary.
    xticks,yticks = [np.linspace(0,m,1+max(8,round(m/(12*s)))).round().astype('int32') for m in size]
    y,x = np.meshgrid((yticks-dy)/s,(xticks-dx)/s,indexing='ij')
    u,v=x/w,(y-rise)/h
    for _ in range(8):
        u = (x-sl*v+2.6*v*(1-v))/(w+(sr-sl)*v+5*v*(1-v))
        bow = .011*w*np.sin(np.pi*u)
        v = (y-rise*(1-u)-bow)/(h+(rise+.046*w)*u-1.24*bow)
    coords = np.dstack((u*raw.width,v*raw.height))
    mesh = []
    for j in range(len(yticks)-1):
        for i in range(len(xticks)-1):
            rect = (int(xticks[i]),int(yticks[j]),int(xticks[i+1]),int(yticks[j+1]))
            corners = coords[[j,j+1,j+1,j],[i,i,i+1,i+1]]
            mesh.append((rect, tuple(corners.ravel())))
    top = raw.transform(size,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC,fillcolor=(248,248,246))
    outline = [(x+dx,y+dy) for x,y in edge()]
    shape = Image.new('L',size)
    ImageDraw.Draw(shape).polygon(outline,255)
    # Side lighting on real paper, no simulated marks on the printed face.
    yy,xx = np.mgrid[:size[1],:size[0]].astype('float32')
    uv = (xx-dx-sl*s*(yy-dy)/(h*s))/(s*w)
    vv = (yy-dy)/(s*h)
    tone = (3.1*np.exp(-((uv-.27)/.32)**2) - 2.3*uv - 2.9*vv
            - 13*np.exp(-((uv-.022)/.024)**2) - 4.9*np.exp(-((uv-.93)/.09)**2))
    tone += np.random.default_rng(72).normal(0,.76,size=uv.shape).astype('float32')
    rgb = np.asarray(top).astype('float32')
    rgb += tone[:,:,None]
    top = Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
    top.putalpha(shape)

    block = Image.new('RGBA',size)
    pen = ImageDraw.Draw(block)
    # Strata along the fore edge and a thin, darker binding return.
    steps = max(4,round(s*depth))
    for j in range(steps,0,-1):
        a = j/steps
        pts = [(x+j, y+j*.83) for x,y in outline]
        lum = 222-27*a + (16,-9,4,-13,13)[j%5]
        pen.polygon(pts,fill=(int(lum),int(lum+3),int(lum+2),255))
    pen.line(outline+[outline[0]], (154,164,162,232),max(1,round(s*1.4)),joint='curve')
    block.alpha_composite(top)
    return block,dx,dy


@lru_cache(2)
def publications(s=2):
    """Tight product group, returned at cover scale with a transparent background."""
    start, top = 530, 104
    size = (1536-start)*s, (690-top)*s
    result = Image.new('RGBA',size)
    def cast(mask, shift_x, shift_y, radius, opacity, rgb):
        field = Image.new('L',size)
        field.paste(mask,(shift_x,shift_y))
        field = field.filter(ImageFilter.GaussianBlur(radius*s)).point(lambda x:x*opacity)
        shade = Image.new('RGBA',size,rgb)
        shade.putalpha(field)
        result.alpha_composite(shade)
    for name,x,y,w,rise,sl,sr,h,depth in BOOKS:
        book,dx,dy = projected_sheet(name,w,rise,sl,sr,h,s,depth)
        bx,by = int((x-start)*s)-dx, int((y-rise-top)*s)-dy
        # Cast shadow on the ground and at the contact edge of the next sheet.
        base = Image.new('L',size)
        bottom = (y+h-top)*s
        ImageDraw.Draw(base).polygon([
            ((x+sl-start)*s,bottom),((x+w+sr-start)*s,bottom+18*s),
            ((x+w+sr-start+85)*s,bottom+10*s),((x+sl-start+68)*s,bottom-7*s)], 255)
        cast(base,0,0,8,.31,(34,57,63))
        alpha = book.getchannel('A')
        cast(alpha,bx+int(s*14),by+int(s*17),s*.9+17,.2,(40,57,64))
        cast(alpha,bx+int(3.7*s),by+int(s*4),4.6,.24,(54,63,63))
        result.alpha_composite(book,(bx,by))
    return result


def scene(s, x=0, y=0, zoom=1, scale=2, inset=False, lower=0):
    s.image(landscape(886*scale,inset),x+zoom*674,y,zoom*886,zoom*438.08,'The Reading Room · Original engraving')
    s.image(publications(scale),x+zoom*530,y+zoom*104+lower,zoom*1006,zoom*586,
            'PDF proofs · Image Reduction, Colour Contrast, Measuring the Book, A Library Made of Lines and the CLI guide')


def features(sheet, x, y, zh=False):
    items = [
        ('profiles','Six document','profiles'),('layouts','Ten distinct','layouts'),
        ('type','Professional','typography'),('repeat','Deterministic','builds')]
    for i,(art,a,b) in enumerate(items):
        xc=x+156*i
        if i:
            sheet.line(xc-78,y+11,xc-78,y+100,'#D4DCDA')
        icon(sheet,art,xc-24,y,48,stroke=2.36)
        if zh:
            caption = ['六类文档','十种布局','专业排版','确定性构建'][i]
            sheet.type(caption,xc,y+91,24,'hei',500,INK,.025,align='middle')
        else:
            sheet.type(a,xc,y+77,20,'sans',610,INK,align='middle',opsz=16)
            sheet.type(b,xc,y+103,20,'sans',450,INK,align='middle',opsz=16)


def masthead(sheet):
    mark(sheet,53,32,86)
    sheet.type('OPEN SOURCE PUBLISHING',162,68,17,'sans',630,INK,.195,opsz=16)
    sheet.type('v0.1.0',577,68,17,'sans',480,SOFT)
    sheet.line(649,52,649,70,SLATE)
    sheet.type('MIT',670,68,17,'sans',620,SOFT,.08)
    sheet.line(54,108,718,108)
    sheet.line(54,108,200,108,TEAL,2)
    sheet.type('Markdown Publisher',51,209,72,'display',655,INK,-.014)
    sheet.type('From Markdown to Publication.',53,274,44,'italic',465,INK,-.009,opsz=40)


def hero(zh=False):
    s = Sheet(1536,664,'Markdown Publisher · From Markdown to Publication.',PAPER,
              'Six document profiles and ten layouts. Original engraved library with five real publication proofs.')
    scene(s)
    masthead(s)
    s.rect(55,330,4,103,ACCENT)
    copy = ['在本地将 Markdown 排版成 PDF。','你可以直接指定布局，也可以让智能体','根据文稿用途和读者选择合适的版式。'] if zh else [
        'Turn Markdown into a publication-ready PDF.',
        'Pick a layout from the command line or let',
        'an agent choose one for your readers.']
    for i,line in enumerate(copy):
        if zh:
            s.type(line,80,353+i*40,29,'song',400,INK,.025,max_width=595)
        else:
            s.type(line,79,352+i*38,28,'serif',418,INK,-.004,opsz=22,max_width=595)
    features(s,121,502,zh)
    return s


def narrow(zh=False):
    s = Sheet(768,820,'Markdown Publisher · Pocket edition',PAPER)
    scene(s,-522,258,.84,inset=True)
    mark(s,39,32,88)
    s.type('OPEN SOURCE PUBLISHING',150,70,21,'sans',620,INK,.15)
    s.type('MIT',723,70,21,'sans',620,SOFT,.09,align='end')
    s.line(39,111,727,111)
    s.line(39,111,179,111,TEAL,2)
    s.type('Markdown Publisher',36,202,73,'display',655,INK,-.014,max_width=698)
    s.type('From Markdown to Publication.',39,260,40,'italic',470,INK,-.006,opsz=39)
    s.rect(42,320,4,71,ACCENT)
    if zh:
        s.type('六类文档，十种布局',66,345,27,'hei',500,INK)
        s.type('在本地生成 PDF',66,389,26,'hei-light',400,INK)
    else:
        s.type('Six profiles, ten layouts.',66,346,26,'sans',615,INK)
        s.type('Local PDF publishing.',66,387,26,'sans',460,INK)
    return s


def social():
    s = Sheet(1280,640,'Markdown Publisher · Editorial elegance. Engineering precision.',PAPER)
    scene(s,-42,0,.884,lower=48)
    mark(s,57,56,106)
    s.type('OPEN SOURCE PUBLISHING',187,99,18.5,'sans',620,INK,.18)
    s.line(58,154,531,154)
    s.line(58,154,200,154,TEAL,2)
    s.type('Markdown',53,277,106,'display',670,INK,-.018)
    s.type('Publisher',53,390,112,'display',670,INK,-.013)
    s.type('From Markdown to Publication.',58,460,35,'italic',470,INK,-.015,opsz=40)
    s.rect(59,522,4,63,ACCENT)
    s.type('Editorial elegance.',81,545,27,'serif',510,INK)
    s.type('Engineering precision.',81,581,27,'serif',510,INK)
    return s


def optimize(img, path):
    # A small custom palette preserves the approved inks and the warm
    # highlights in the landscape without introducing noise into the paper.
    rgb=img.convert('RGB')
    palette = rgb.quantize(212, method=Image.Quantize.MEDIANCUT,
                           dither=Image.Dither.NONE).getpalette()[:636]
    for shade in [INK,TEAL,SLATE,ACCENT,PAPER,SOFT,'#FFFFFF','#C4D7D4','#FDF4D8',
                  '#476F74','#193E47','#3E6872','#E2DECD','#CAD3BC','#FFC3B5']:
        palette.extend(ImageColor.getrgb(shade))
    for t in np.linspace(0,1,29):
        palette.extend([round(a*t+b*(1-t)) for a,b in zip((250,245,223),(80,111,118))])
    reference=Image.new('P',(1,1))
    reference.putpalette(palette)
    indexed=rgb.quantize(palette=reference,dither=Image.Dither.NONE)
    data=np.asarray(rgb)
    indices=np.array(indexed)
    for i,shade in enumerate([INK,TEAL,SLATE,ACCENT,PAPER,SOFT,'#FFFFFF']):
        indices[(data==ImageColor.getrgb(shade)).all(axis=2)]=212+i
    web=Image.fromarray(indices)
    web.putpalette(palette)
    save_png(web,path)


def build():
    check_samples()
    for zh, suffix in [(False,''),(True,'-zh')]:
        for name, art, width in [('hero', hero(zh), 3072),('hero-mobile',narrow(zh),1536)]:
            filename = name+suffix
            target=WEB/f'{filename}.png'
            im=art.export('artwork/'+filename,width,png=target)
            optimize(im,target)
    social().export('artwork/social-preview',1280,aa=2,png=WEB/'social-preview.png')


if __name__ == '__main__':
    build()
