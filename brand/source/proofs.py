"""Landscape and contrast chart for the illustrated design notes."""
from random import Random
from PIL import ImageColor
from printshop import WEB, INK, TEAL, SLATE, ACCENT, PAPER, SOFT, Sheet


def contrast(hex_code):
    def lum(color):
        rgb = [v/255 for v in ImageColor.getrgb(color)]
        linear = [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb]
        return sum(v*f for v,f in zip(linear,(.2126,.7152,.0722)))
    return (lum(PAPER)+.05)/(lum(hex_code)+.05)


def chart():
    s = Sheet(1200, 460, 'Contrast against Paper', PAPER)
    for k in [0,2,4,6,8,10]:
        y=377-29.4*k
        s.type(str(k),82,y+8,22,'sans',490,SOFT,align='end')
        s.line(105,y,1150,y,'#B7C5C4',1.5 if k==0 else 1)
    s.type('Contrast ratio',55,41,23,'sans',620,INK)
    for i,(label,color) in enumerate([('Slate',SLATE),('Teal',TEAL),('Accent',ACCENT),('Ink',INK)]):
        x,value = 240+258*i,contrast(color)
        h=value*29.4
        s.rect(x-57,377-h,114,h,color)
        s.type(f'{value:.2f}',x,361-h,28,'sans',660,INK,align='middle')
        s.type(label,x,422,26,'sans',550,INK,align='middle')
    return s


def alpine():
    s=Sheet(1600,500,'The Far Shore',description='An imaginary alpine basin in seven layers of atmospheric perspective.')
    rng = Random(290)
    u=rng.uniform
    def gradient(label,a,b):
        s.defs[label]=f'<linearGradient id="{label}" x2="0" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
        return f'url(#{label})'
    def line(points,fill='none',stroke='none',weight=1,alpha=1):
        d='M'+' '.join(f'{float(x):.1f},{float(y):.1f}' for x,y in points)
        s.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{weight}" opacity="{alpha:.2f}"/>')
    def between(a,b,offset,depth=4):
        if depth<1:
            return [a,b]
        x,y=(a[0]+b[0])/2+u(-1,1)*offset*.44, (a[1]+b[1])/2+u(-1,1)*offset
        return between(a,(x,y),offset*.57,depth-1)[:-1]+between((x,y),b,offset*.57,depth-1)
    def crag(points,rough,depth=5):
        return [p for a,b in zip(points,points[1:]) for p in between(a,b,rough,depth)[:-1]]+[points[-1]]
    def ridge(points,c,rough,depth=5):
        edge=crag(points,rough,depth)
        line(edge+[(1600,502),(-2,502)],c)
        return edge
    s.rect(0,0,1600,500,gradient('sky','#C4D7D4','#FFF2D7'))
    s.add('<ellipse cx="423" cy="244" rx="618" ry="185" fill="url(#glow)"/>')
    s.defs['glow']='<radialGradient id="glow"><stop stop-color="#FFF6D8"/><stop offset="1" stop-color="#FFF6D8" stop-opacity="0"/></radialGradient>'
    for x,y,w in [(121,85,268),(352,164,362),(1304,80,176),(1137,154,367),(695,52,284)]:
        for i in range(16):
            xx=x+u(-w,w)*.62
            yy=y+u(-18,18)
            span=u(.1,.63)*w
            line(crag([(xx-span,yy+3),(xx,yy-4),(xx+span,yy+1)],4,3),'#fff9e5',alpha=u(.1,.5))
    ridge([(-3,201),(115,241),(215,186),(278,233),(403,145),(513,226),(639,164),(727,199),(991,242),
           (1150,205),(1240,132),(1344,192),(1454,137),(1602,172)],'#c2c7b9',13)
    ridge([(-3,231),(205,264),(280,226),(373,266),(436,236),(503,268),(667,168),(742,228),(983,221),
           (1245,256),(1386,211),(1483,241),(1603,173)],gradient('air','#94A8A4','#F9EED4'),12)
    peak=[(302,363),(518,286),(598,267),(739,186),(796,162),(849,88),(881,76),(914,37),
          (939,46),(979,91),(1020,107),(1088,168),(1143,176),(1262,275),(1423,365)]
    edge=crag(peak,10)
    line(edge+[(1423,411),(302,411)],gradient('rock','#416474','#BCC9BC'))
    # Planes of the mountain. Follow the light from the left all the way
    # to the valley floor. Long fissures break into hand-sized cuts.
    seams=[(409,1),(521,.7),(581,.94),(639,.73),(712,.93),(758,.51),(778,.98),(829,.67),
           (861,.87),(883,.46),(894,.96),(913,.75),(922,.38),(956,.53),(964,.09),
           (975,.33),(987,.12),(1015,.41),(1043,.16),(1069,.25),(1097,.03),(1136,.34),(1150,.1),
           (1172,.42),(1201,.12),(1257,.27),(1340,.05)]
    def profile(x):
        return min(edge,key=lambda p:abs(p[0]-x))
    def fan(x,how):
        sx,sy=profile(x)
        dx=(x-944)*.65+u(-29,25)
        return crag([(sx,sy),(sx+dx*.2+u(-18,18),sy+(367-sy)*.29),
                     (sx+dx*.42+u(-27,16),sy+(367-sy)*.56),(x+dx,375)],how,4)
    boundaries=[fan(x,9) for x,_ in seams]
    for i,(x,light) in enumerate(seams[:-1]):
        left,right=boundaries[i:i+2]
        shape=left+right[::-1]+[p for p in edge[::-1] if left[0][0]<p[0]<right[0][0]]
        line(shape, '#FFFAE8' if light>.5 else '#153F50',alpha=abs(light-.48)*1.72)
        for j in range(13):
            f=u(0,1)
            y0=rng.randint(0,13)
            pts=[(a[0]*(1-f)+b[0]*f+u(-2,2),a[1]*(1-f)+b[1]*f) for a,b in zip(left,right)]
            line(pts[y0:y0+rng.randint(5,35)],stroke=rng.choice(['#F6F2DC','#234651','#3E6872']),weight=round(u(.6,2.1),2),alpha=u(.18,.59))
    line([p for p in edge if p[0]<920]+crag([(914,37),(855,161),(772,201),(666,251),(302,363)],19), '#FDF4D8',alpha=.72)
    rng.seed(174)
    for j in range(5):
        cuts=[]
        for k in range(185):
            x=u(470,1212)
            top=profile(x)[1]
            y=u(top+6,357)
            dx=(x-925)*.066+u(-3,4)
            dy=u(2,14)
            cuts.append(f'M{x:.1f} {y:.1f}l{dx:.1f} {dy:.1f}l{dx*.3:.1f} {1:1d}')
        hue='#234651' if j%2 else '#FDF3D3'
        s.add('<path d="'+''.join(cuts)+f'" stroke="{hue}" stroke-width=".85" opacity=".31" fill="none"/>')
    s.rect(0,250,1600,138,gradient('haze','#E2DECD00','#EAE4CF'))
    ridge([(-1,187),(101,217),(225,265),(343,279),(494,326),(624,339),(842,319),(947,282),(1072,302),
           (1184,245),(1258,264),(1363,230),(1460,202),(1602,231)],gradient('hills','#517581','#EFE2C1'),8)
    ridge([(-2,260),(191,275),(409,346),(732,368),(936,330),(1176,298),(1312,276),(1601,224)],
          gradient('below','#577A7C','#CAD3BC'),6)
    s.rect(-4,365,1608,140,gradient('lake','#E4DCBE','#638C8C'))
    for k in range(192):
        x,y=u(143,1180),u(365,502)
        line([(x,y),(x+u(8,100),y)],stroke=rng.choice(['#FFF1CF','#406574']),weight=u(.65,1.5),alpha=u(.12,.46))
    def pine(x,y,h,color):
        pts=[(x,y-h)]
        w=h*u(.115,.245)
        for i in range(1,14):
            dx=w*i/13
            v=y-h+i*h/13
            pts.extend([(x+dx*u(.15,.44),v-h*.12),(x+dx*u(.74,1.22),v)])
        line(pts+[(x+x-a,b) for a,b in pts[::-1]],color)
    for coords,color,scale in [
        ([(-2,284),(140,317),(238,334),(332,353),(459,378),(668,393)],'#476F74',18),
        ([(781,406),(951,369),(1065,362),(1178,331),(1330,327),(1444,301),(1603,240)],'#40616A',15),
        ([(-3,329),(132,373),(229,386),(368,443),(587,468)],'#2C515D',32),
        ([(536,512),(711,473),(947,448),(1199,401),(1402,327),(1605,315)],'#284953',33)]:
        points=crag(coords,6,5)
        bottom = max(points[0][1],points[-1][1])+3
        line(points+[(points[-1][0],bottom),(points[0][0],bottom)],color)
        for x,y in points:
            pine(x,y+4,u(3,scale),color)
        for j in range(3):
            d=[]
            for x,y in points:
                v=u(.26,.94)
                yy=y+(bottom-y)*v
                d.append(f'M{x:.1f} {yy:.1f}l{u(-2.5,2.5):.1f} {u(-9,1):.1f}')
            s.add('<path d="'+''.join(d)+'" stroke="#E7EAD1" stroke-width=".8" opacity=".24" fill="none"/>')
    for x in list(range(-15,211,7))+list(range(1349,1620,7)):
        h=157-(x if x<250 else 1590-x)*.47
        pine(x,512,h*u(.53,1.43),rng.choice(('#193E47','#21444E','#1E404A')))
    for x,y in [(0,405),(1600,373)]:
        direction=1 if x==0 else -1
        shore=[(x,y),(x+84*direction,y+25),(x+174*direction,y+58),(x+290*direction,505)]
        line(crag(shore,6,4)+[(x,506)],'#1B3F4A')
    return s


def build(target=WEB/'press'):
    for item, draw, w in [('far-shore',alpine,2400), ('contrast',chart,1800)]:
        draw().export('illustration/'+item,w,aa=2,png=target/f'{item}.png')


if __name__=='__main__':
    build()
