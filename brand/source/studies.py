"""Five figures from the identity, and the measurements for the research note."""
import numpy as np
from PIL import Image

from identity import mark
from printshop import ACCENT, INK, RULE, PAPER, SOFT, TEAL, BRAND, WEB, Sheet, save_png

PRESS = WEB/'press'


def measure():
    s = Sheet(1360, 520, 'The book on its construction grid', PAPER)
    # The dashed frame stands 64 units from a 512 by 332 viewBox.
    x, y = 141, 94
    pad = 64
    mark(s,x,y,512)
    s.rect(x-pad,y-pad,640,460,'none',f'stroke="{TEAL}" stroke-width="2" stroke-dasharray="8 8"')
    s.rect(x,y,512,332,'none',f'stroke="{RULE}" stroke-width="1.6"')
    for edge in [x,x+512]:
        s.line(edge,y-14,edge,y-42,SOFT,1.6)
    s.line(x,y-28,x+212,y-28,SOFT,1.6)
    s.line(x+300,y-28,x+512,y-28,SOFT,1.6)
    s.type('512',x+256,y-16,34,'sans',575,INK,align='middle')
    for edge in [x-pad,x]:
        s.line(edge,437,edge,471,ACCENT,2.7)
    s.line(x-pad,454,x,454,ACCENT,2.7)
    s.type('64',x+17,466,34,'sans',590,ACCENT)
    s.line(802,65,802,455,RULE,2)
    for j,(label,value) in enumerate([('Book width','512 units'),('Book height','332 units'),('Clear space','64 units per side')]):
        s.type(label.upper(),874,120+j*135,24,'sans',590,SOFT,.14)
        s.type(value,871,176+j*135,47,'serif',520,INK)
    return s


def variants():
    s = Sheet(1440, 398, 'Three drawings for three scales', PAPER)
    for x in [492,948]:
        s.line(x,44,x,354,RULE,2)
    mark(s,98,76,330)
    s.rect(597,34,246,246,INK,'rx="10"')
    mark(s,628,96,184,PAPER,'avatar')
    mark(s,1064,92,224,None,'micro')
    for x, name in [(264,'Full mark'),(720,'Avatar'),(1176,'Small mark')]:
        s.type(name,x,353,37,'serif',500,INK,align='middle')
    return s


def editions():
    s = Sheet(1440, 415, 'How the page changes shape', PAPER)
    for x, w, h, label, detail in [(255,330,143,'Banner','1536 × 664'),(720,207,221,'Mobile','768 × 820'),
                                    (1185,330,165,'Social','1280 × 640')]:
        x0 = x-w/2
        top = 251-h
        s.rect(x0,top,w,h,'#E5EEEC',f'stroke="{TEAL}" stroke-width="2.7"')
        s.rect(x0+7,top+7,w-14,h-14,PAPER)
        if h>w:
            mark(s,x0+14,top+15,31)
            s.line(x0+15,top+51,x0+w-15,top+51,INK,6.2)
            s.line(x0+15,top+66,x0+w*.64,top+66,TEAL,3.5)
            xx,yy,span=x0+79,top+100,120
        else:
            mark(s,x0+14,top+15,31)
            s.line(x0+15,top+50,x0+w*.52,top+50,INK,6.2)
            if h==165:
                s.line(x0+15,top+63,x0+w*.45,top+63,INK,6.2)
            s.line(x0+15,top+83,x0+w*.4,top+83,TEAL,3.5)
            xx,yy,span=x0+185,top+41,135
        s.add(f'<path d="M{xx} 244L{xx+span*.10} {yy+17}L{xx+span*.6} {yy}'
              f'L{xx+span*.6} 244Z" fill="{TEAL}"/>')
        for i in [0,1]:
            d=xx+span*(.64+i*.18)
            s.add(f'<path d="M{d} 244V{yy+23+i*16}l{span*.14} -5V244Z" fill="{SOFT}"/>')
        s.type(label,x,316,39,'serif',570,INK,align='middle')
        s.type(detail,x,368,30,'sans',495,SOFT,align='middle')
    return s


def readings(path=PRESS/'far-shore.png'):
    """Equal-area block means of an original illustration. A code-value metric only."""
    a=np.asarray(Image.open(path).convert('RGB'),dtype=np.float64)
    if a.shape != (750,2400,3):
        raise ValueError('The note uses a 2400 by 750 source.')
    gray=a @ np.array([.299,.587,.114])
    for b in (1,2,5,10,25,50):
        tile = gray.reshape(750//b,b,2400//b,b)
        means = tile.mean(axis=(1,3))
        error = np.sqrt(((tile-means[:,None,:,None])**2).mean())
        yield b, means.shape[1], float(means.mean()), float(means.std()), float(error)


def build(target=PRESS):
    for name, fn, width in [('clear-space',measure,2040),('variants',variants,2160),('editions',editions,2160)]:
        fn().export('illustration/'+name,width,aa=2,png=target/(name+'.png'))
    library=Image.open(BRAND/'illustration/reading-room.png')
    drawing=(BRAND/'illustration/reading-room.svg').read_text(encoding='utf-8')
    # Retain sky over the lantern. A second crop isolates the portico and its book.
    for name, box, width in [('library',(0,0,4500,1740),2160),('portico',(1780,409,3960,1377),1800)]:
        # Resize the single channel of ink coverage before applying its palette.
        layer=Image.fromarray(np.asarray(library.crop(box)))
        im=layer.resize((width,round(layer.height*width/layer.width)),Image.Resampling.LANCZOS)
        im.putpalette(library.getpalette())
        save_png(im,target/(name+'.png'))
        x,y,w,h=box[0]/2.5,box[1]/2.5,layer.width/2.5,layer.height/2.5
        svg=drawing.replace('width="1800" height="890" viewBox="0 0 1800 890"',
                            f'width="{w:g}" height="{h:g}" viewBox="{x:g} {y:g} {w:g} {h:g}"',1)
        if svg == drawing:
            raise ValueError('Update the illustration crop for the revised master.')
        (BRAND/'illustration'/(name+'.svg')).write_text(svg,encoding='utf-8',newline='\n')


if __name__=='__main__':
    build()
    for b,width,mu,sd,rms in readings():
        print(f'{b:2d} {width:4d} {mu:.2f} {sd:.2f} {rms:.2f}')
