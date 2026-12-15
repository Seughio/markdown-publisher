"""An original copperplate-style elevation of a fictional reading room.
All geometry is in plate units. The same etched impressions are reused for
small groups of foliage, window mouldings, balusters and columns.
"""
import math
from random import Random
from printshop import BRAND, PAPER, Sheet, raster, save_png

W, H = 1800, 890
rng = Random()
r, u, pick = rng.random, rng.uniform, rng.choice
pi, sin, cos, sqrt = math.pi, math.sin, math.cos, math.sqrt
paper, steel = (248, 247, 244), (35, 67, 80)
inks = ['#%02x%02x%02x' % tuple(round(a+(b-a)*i/100) for a, b in zip(paper, steel)) for i in range(101)]


def ink(t):
    return 'none' if t is None else inks[max(0, min(100, int(t)))]


def n(x):
    return str(round(x, 1)).removesuffix('.0')


def pt(x, y):
    return n(x)+' '+n(y)


def path(d, t=78, w=1.4, fill=None):
    if not d:
        return
    if t is None:
        put(f'<path fill="{ink(fill)}" d="{d}"/>')
    else:
        put(f'<path d="{d}" fill="{ink(fill)}" stroke="{ink(t)}" stroke-width="{n(w)}"/>')


def line(x, y, x1, y1, t=78, w=1.4):
    path('M'+pt(x, y)+'L'+pt(x1, y1), t, w)


def box(x, y, w, h, f, border=None, sw=1.2):
    path(f'M{pt(x, y)}h{n(w)}v{n(h)}h{n(-w)}Z', border, sw, f)


def oval(x, y, a, b, fill=0, stroke=78, w=1.2):
    put(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(a)}" ry="{n(b)}" fill="{ink(fill)}" '
        f'stroke="{ink(stroke)}" stroke-width="{n(w)}"/>')


def group(name='', transform='', opacity=1):
    label = f' id="{name}"' if name else ''
    put(f'<g{label} transform="{transform or "translate(0)"}" opacity="{opacity}">')


def end():
    put('</g>')


def symbol(name, fn, *args):
    start = len(sheet.body)
    fn(*args)
    sheet.defs[name] = f'<g id="{name}">'+''.join(sheet.body[start:])+'</g>'
    del sheet.body[start:]


def stamp(name, x, y, sx=1, sy=None, angle=0):
    sy = sx if sy is None else sy
    put(f'<use xlink:href="#{name}" transform="translate({pt(x,y)}) rotate({n(angle)}) scale({sx:.3f} {sy:.3f})"/>')


def ruled(x, y, width, height, spacing, tone=62, weight=.9, lean=0, skip=.0):
    """Close-set graver strokes clipped to a rectangular masonry surface."""
    d = []
    a = x-max(lean, 0)
    while a < x+width-min(lean, 0):
        if r() >= skip:
            a0, a1 = min(x+width, max(x, a)), min(x+width, max(x, a+lean))
            start = y + ((a0-a)/lean*height if lean else 0)
            stop = y+height + ((a1-a-lean)/lean*height if lean else 0)
            d.append('M'+pt(a0, start)+'L'+pt(a1, stop))
        a += u(.89, 1.11)*spacing
    path(''.join(d), tone, weight)


def horizontal(x, y, length, depth, gap=3.4, tone=63, weight=1, broken=0):
    d = []
    for i in range(int(depth/gap)):
        v = y+(i+.4)*gap
        x0 = x+u(0, broken)*length
        x1 = x+length-u(0, broken)*length
        d.append('M'+pt(x0, v)+'L'+pt(x1, v+u(-.7, .7)))
    path(''.join(d), tone, weight)


def courses(x, y, width, h, size=15, depth=36):
    d = []
    for i in range(int(h/size)):
        y0 = y+i*size
        d.append(f'M{pt(x,y0)}h{n(width)}')
        x0 = x+u(0, .65)*size*2.3
        while x0 < x+width:
            d.append(f'M{pt(x0,y0)}v{n(size)}')
            x0 += size*u(1.8, 3)
    path(''.join(d), depth, .85)


def baluster():
    path('M-4 0H4L2 3C1 5 5 7 3 10L1 11L2 15H4V17H-4V15H-2L-1 11L-3 10C-5 7 -1 5 -2 3Z',78,.9,7)
    path('M0 2L1 5Q5 8 1 11V15',72,1.6)


def urn():
    path('M-9 0H9V-5L4-7L3-12Q13-17 10-25H-10Q-13-17 -3-12L-4-7L-9-5Z',85,1.4,4)
    path('M-12-25H12L4-28L1-30Q5-37 0-38Q-5-37-1-30L-4-28Z',85,1.2,8)
    path('M-8-22Q-7-15-2-14M-4-23L-1-14M1-23L2-15M7-23Q6-16 3-14M-7-4H8',75,1.7)
    path('M5-23L10-23Q11-17 3-12L4-6L0-6L0-13Z',None,1,73)


def sash():
    # Two-storey architrave with a fanlight, voussoirs and a stone mullion.
    path('M-21 0V-58A21 21 0 0 1 21-58V0',75,1.45,6)
    path('M-18 0V-58A18 18 0 0 1 18-58V0',78,.95,15)
    path('M-14 0V-58A14 14 0 0 1 14-58V0Z',94,2.2,72)
    path('M-11-1V-58A11 11 0 0 1 10-63L-1-45L-6-10Z',None,0,95)
    for k in range(7):
        a = k*pi/6
        line(cos(a)*14, -58-sin(a)*14, cos(a)*21, -58-sin(a)*21, 79, .85)
    path('M-4-81H4L3-72H-3Z',81,1.2,3)
    path('M-13-57H13M-13-42H13M-13-24H13M0-70V-1M-10-67L0-57L10-67',15,1.5)
    path('M-14-1V-54M-21-56V-1M17-57V-1M-24 2H23',75,2)
    box(-24, -1, 48, 5, 7, 86)
    box(-21, 5, 44, 3, 76)
    for k in [-17, 17]:
        box(k-2, 6, 5, 6, 13, 74, .8)
    path('M-23-59h10v3h-10ZM13-59h10v3H13Z',66,.9,3)


def casement():
    box(-21,-65,42,66,8,71)
    box(-15,-60,30,60,88,91,1.8)
    path('M-12-3L12-48V-3Z',None,0,57)
    path('M0-57V-1M-14-42H14M-14-27H14M-14-12H14',18,1.3)
    path('M-19-62V0M17-61V0M22-65V1',78,1.7)
    path('M-26-66H26L22-61H-22Z',79,1.2,4)
    path('M-26-68L0-80L26-68Z',79,1.2,13)
    path('M-20-69L0-78L20-69M-23-60H23M-21 5H24',80,2)
    box(-24,0,48,4,5,80)


def column():
    # The shaft broadens towards the stylobate. The capital has paired
    # volutes, overlapping leaves and a separate ring of egg-and-dart.
    path('M-13 24C-13 65-15.5 142-16 196H16C15.5 142 13 65 13 24Z',93,1.6,1)
    path('M6 25L13 25L16 196H9Z',None,1,60)
    path('M-13 24H13V49L-13 32Z',None,1,64)
    for i in range(13):
        a = (i-6)*pi/12.8
        x0, x1 = sin(a)*12.8, sin(a)*15.9
        path('M'+pt(x0,27)+'Q'+pt((x0+x1)/2,89)+' '+pt(x1,195),80 if i>6 else 56,1.45 if i>7 else .86)
    for i in range(24):
        y = u(30,192)
        line(u(7,10),y,14,y-3,85,.72)
    for y, b, h, c in [(194,16,2,9),(197,18,4,15),(201,17,2,60),(204,20,4,5),(208,22,5,10),(213,23,4,55)]:
        box(-b,y,b*2,h,c,85,1.2)
        box(b*.4,y,b*.6,h,60)
    path('M-23 3L-14 24H14L23 3Z',83,1,64)
    for i in range(-3,4):
        x=i*4
        path(f'M{x} 21q-1-8-6-10q0-5 4-2l2 6l1-7q5-3 4 3Z',86,.88,10 if i<2 else 35)
    for side in (-1,1):
        group(transform=f'scale({side} 1)')
        path('M6 15Q7 3 18 4C29 4 23 19 16 15C10 13 15 6 19 9Q21 12 18 12',91,1.4,8)
        end()
    for y, b, h, c in [(0,26,3,2),(3,24,2,57),(20,16,3,6),(23,15,2,55)]:
        box(-b, y, b*2, h, c, 85, 1)
    path('M-16 19H16M-26 0H26M-21 216H21',89,2.1)


def cornice(x, y, w, ornate=True):
    for dy, ledge, height, shade in [(-2,5,3,2),(2,3,3,45),(5,1,3,20),(8,0,8,64),(16,0,4,9),(21,-2,2,78)]:
        box(x-ledge,y+dy,w+ledge*2,height,shade,80,1.05)
    if ornate:
        for i in range(4, int(w)-5, 10):
            box(x+i,y+8,5,6,5,78,.8)
    line(x-4,y-3,x+w+5,y-3,91,1.7)
    line(x,y+23,x+w,y+23,91,1.6)


def railing(x, y, w):
    box(x,y,w,24,59,72)
    for i in range(6,int(w)-4,11):
        stamp('baluster', x+i, y+4, .97)
    box(x-2,y-1,w+4,4,3,80)
    box(x,y+20,w,4,6,78)
    for i in range(0,int(w)-2,66):
        box(x+i,y-2,10,23,4,76)
        box(x+i-2,y-4,14,4,7,68)
        line(x+i+7,y+1,x+i+7,y+20,55,1.8)


def dome():
    group('reading-room', 'translate(1244 0)')
    # Lantern
    oval(0, 77, 36, 10, 39, 85, 1.8)
    box(-20, 39, 40, 34, 7, 86, 1.7)
    for k in [-13,0,13]:
        stamp('sash', k, 71, .26, .34)
    path('M-26 40Q-14 29-11 25Q-5 13 0 13Q5 13 11 25L26 40Z',80,1.6,20)
    path('M-25 37H25M-22 43H22M-26 72H26M-30 76H30M0 16V8',88,2.3)
    oval(0, 8, 3.4, 4.3, 67, 92)
    path('M-11 35Q0 12 0 18Q11 26 19 35Z',None,1,69)
    # Lobed copper roof with contour-following graver lines
    path('M-141 219C-136 41 136 41 141 219Q0 193-141 219Z',92,2.5,26)
    for i in range(112):
        a = -pi/2 + pi*(i+.3)/112
        z = 140*sin(a)
        yy = 219-15*cos(a)
        d = 'M'+pt(z,yy)+'C'+pt(z*.96,127)+' '+pt(z*.48,88)+' '+pt(z*.12,85)
        dark = .45+.5*sin(2.4*a+.3)
        path(d,50+34*dark+u(-8,8),.57+2.25*dark)
    for i in range(14):
        a = -pi/2 + pi*i/13
        z = 140*sin(a)
        yy = 219-15*cos(a)
        for dx, t, w in [(0,93,5.2),(-1,3,2.4)]:
            d = 'M'+pt(z+dx,yy)+'C'+pt(z*.96+dx,127)+' '+pt(z*.48+dx,88)+' '+pt(z*.12+dx,85)
            path(d,t,w)
    for i in range(47):
        a = i/48*pi/2
        yy = 218-134*sin(a)
        z = 140*cos(a)
        path(f'M{pt(-z, yy)}Q0 {n(yy-30*cos(a))} {pt(z, yy)}',46 if i%9 else 79,.7 if i%9 else 1.4)
    path('M-26 83Q0 78 26 83M-30 87Q0 82 30 87',89,2.7)
    # The drum is slightly elliptical from below.
    path('M-146 218Q0 186 146 218V351H-146Z',83,1.7,9)
    for i in range(-141,143,3):
        f = i/144
        line(i,223,i,341,58,2.1 if f>.45 else .8)
    for i in range(13):
        a = pi*(i-6)/13
        k = cos(a)
        x = 145*sin(a)
        if i%2:
            stamp('sash', x, 326-15*k, k*1.03, .93)
        else:
            stamp('column', x, 240-15*k, max(.24,k*.61),.436)
    for y, h, color, w in [(218,4,5,144),(223,6,67,146),(230,5,5,151),(236,5,66,148),
                           (241,3,2,144),(332,4,10,148),(336,9,66,154),(343,10,7,154)]:
        path(f'M{-w} {y}q{w} -33 {2*w} 0v{h}q{-w} -33 {-2*w} 0Z',82,1.35,color)
    for i in range(-12,13):
        a = i*pi/25
        oval(146*sin(a), 226-16*cos(a)**2, max(1,3.3*cos(a)), 2.5, 7, 86,.9)
    path('M-157 348L-178 373H175L157 348Z',79,1.4,28)
    end()


def wing(length):
    box(0,1,length,277,7,81,1.6)
    courses(0,25,length,248,12)
    ruled(6,24,length-15,191,3.3,42,.78,0,.16)
    box(0,23,length,12,57)
    path(f'M1 35H{length-1}M1 123H{length-1}M2 130H{length-2}',76,1.3)
    for i in range(42,length,76):
        stamp('sash',i,111,.85,.84)
        stamp('casement',i,205,.82,.86)
        box(i-17, 242,34,23,69,88,1.3)
        path(f'M{i-13} 247h26m-17-4v20m9-20v20',13,1.2)
        for j in [-29,27]:
            ruled(i+j,34,4,181,1.4,50,1.1)
    for y,h,f in [(211,6,4),(218,4,79),(223,5,5),(269,4,52),(274,8,11)]:
        box(-3,y,length+6,h,f,78)
    cornice(-3,0,length+6)
    railing(-3,-28,length+6)


def pavilion():
    box(-3,-3,147,293,8,86,1.7)
    courses(-2,30,144,255,14)
    for x in [41,100]:
        stamp('sash',x,113,.98,.96)
        stamp('casement',x,208,.95,.94)
        stamp('sash',x,284,.91,.54)
    for x in [2,64,124]:
        box(x,25,14,194,2,70)
        ruled(x+8,25,6,194,2.3,74,1)
        box(x-3,22,21,6,32,82)
        box(x-2,214,20,5,16,71)
    box(-6,219,151,7,9,81)
    box(-6,226,151,4,68,88)
    cornice(-8,-3,158)
    path('M-10-6L69-38L151-6Z',86,1.8,8)
    path('M5-9L69-33L134-9ZM19-11L69-28L119-11',83,1.6)
    oval(69,-18,8,6,24,80)
    for x,y in [(0,-10),(69,-38),(141,-10)]:
        stamp('urn',x,y,.68)


def tympanum(width):
    w, k = width, width//2
    path(f'M-11 0L{k}-96L{w+11} 0Z',97,2.7,2)
    path(f'M2-2L{k}-88L{w-2}-2M17-3L{k}-80L{w-17}-3',87,2)
    path(f'M52-6L{k}-73L{w-52}-6Z',83,2.7,11)
    for i in range(55,k,3):
        height = (i-54)*65/(k-54)
        for x in (i,w-i):
            line(x,-6,x,-6-height,65, .9 if x<k else 1.5)
    for i in range(9,k,9):
        v = 5+82*i/k
        for x in (i,w-i):
            line(x,-v,x,-v+4.4,78,3.2)
    group(transform=f'translate({k} -34)')
    for side in (-1,1):
        group(transform=f'scale({side} 1)')
        path('M25 0C47-21 65 24 93 7Q105 18 120 13C102 27 72 27 48 15L21 15Z',74,1.2,4)
        for i in range(15):
            x = i*6+30
            y = 5+11*sin(i*.14)
            path(f'M{pt(x,y)}q-5-5-2-9q6 2 4 10q5-4 8-2q-1 6-9 6Z',82,1.1,7)
        end()
    oval(0,0,31,30,9,81,2.1)
    oval(0,0,26,25,46,86)
    path('M-18-11Q-6-12 0-6Q6-12 18-11V10Q6 9 0 14Q-6 9-18 10ZM0-6V13',83,1.5,1)
    path('M-21-7V13Q-6 11 0 17Q6 11 21 13V-7',7,2)
    end()
    stamp('urn', k,-95,.88)
    stamp('urn', 2,-4,.68)
    stamp('urn', w-2,-4,.68)


def portico():
    width = 528
    box(0,0,width,320,33,95,2.1)
    courses(0,33,width,280,15,64)
    ruled(2,26,524,225,3.15,79,1.25)
    path('M0 31H528V119L412 65H0Z',None,0,74)
    for i in range(5):
        x = i*96+72
        stamp('sash',x,119,1.12,.97)
        if i==2:
            path('M227 253V174A37 37 0 0 1 301 174V253Z',85,3,93)
            for b in (238, 267):
                box(b,175,23,76,83,11,1.5)
                box(b+3,179,17,46,75,40)
                box(b+3,232,17,15,76,41)
            path('M231 168H297M264 141V168M245 146L264 168L283 146',14,1.4)
        else:
            stamp('casement',x,233,1.18,1.1)
        # Inside the porch, details are overlaid with fine oblique shadow.
        ruled(x-32,47,64,197,3.9,87,.95,58)
        stamp('sash',x,321,1.14,.65)
    for y, h, f in [(253,5,4),(259,5,63),(265,5,11),(271,5,65)]:
        box(-4,y,536,h,f,87)
    for i in range(6):
        x = 24+i*96
        path(f'M{x-10} 42h26l25 211h-28Z',None,1,59)
        for off in range(0,28,3):
            line(x-10+off,42,x+13+off,253,89,1.1)
        stamp('column',x,39,1.05,.989)
    box(-4,21,536,15,8,85)
    for i in range(6):
        x = 23+i*96
        for k in [-8,-4,0,4,8]:
            line(x+k,23,x+k,34,60,1.6)
    box(-6,36,540,3,74,86)
    cornice(-6,-4,540)
    tympanum(width)
    # Broad stair and carved cheek walls
    for i in range(16):
        a = 108-i*3.6
        y = 258+i*4.35
        box(a,y,width-2*a,4.4,17+u(-8,16),79,1.22)
        line(a,y+2,width-a,y+2,50,1)
    for side in [1,-1]:
        group(transform='translate(528) scale(-1 1)' if side<0 else 'translate(0)')
        path('M38 326L90 255H114L65 326Z',85,1.9,4)
        path('M65 326L114 256L114 326Z',82,1.6,53)
        path('M33 324H69V337H33ZM88 244H116V264H88Z',80,1.8,7)
        path('M34 329H67M86 250H115M53 322L93 267',80,1.6)
        stamp('urn',102,244,.88)
        end()


def library():
    group('the-library')
    dome()
    group('east-wing','matrix(.85 .14 0 1 1448 354)')
    wing(422)
    ruled(0,-4,422,274,3.1,80,1.45)
    end()
    group('west-wing','matrix(1 -.082 -.013 1 525 422)')
    wing(975)
    end()
    group('west-pavilion-return','matrix(1 .26 0 1 654 400)')
    box(0,0,79,289,45,85)
    courses(1,17,78,260)
    stamp('sash',40,111,.78,.92)
    stamp('casement',40,207,.8,.9)
    ruled(0,0,79,287,3,85,1.4)
    cornice(0,-3,79)
    end()
    group('west-pavilion','matrix(1 -.087 -.015 1 516 413)')
    pavilion()
    end()
    group('porch-return','matrix(1 .29 -.01 1 1418 328)')
    box(0,-4,98,311,62,86,1.7)
    courses(1,42,97,254)
    stamp('sash',50,122,1,.94)
    stamp('casement',50,229,.95,1.14)
    ruled(0,39,98,216,2.8,91,1.1)
    stamp('column',78,39,.88,.99)
    box(0,22,102,17,38,83)
    cornice(0,-3,105)
    for y in [254,259,264]:
        box(0,y,100,4,22,80)
    end()
    group('portico','matrix(1 -.082 -.012 1 890 371)')
    portico()
    end()
    end()


def scallop(x, y, a, b, count, wobble):
    phase = u(0,6.3)
    pts = []
    for i in range(count):
        t = 2*pi*i/count
        s = 1+wobble*(sin(4*t+phase)+.52*cos(7*t+phase*2)+u(-.84,.84))
        pts.append(pt(x+cos(t)*a*s, y+sin(t)*b*s))
    return 'M'+' '.join(pts)+'Z'


def leaf(x, y, a, length, tone):
    dx, dy = cos(a)*length, sin(a)*length
    fat = u(.15,.42)
    path('M'+pt(x,y)+'q'+pt(dx*.5-dy*fat,dy*.5+dx*fat)+' '+pt(dx,dy)+'q'
         +pt(-dx*.58+dy*fat,-dy*.58-dx*fat)+' '+pt(-dx,-dy)+'Z',tone, .7, tone-u(0,24))


def sprig(dark):
    # A small branch, with spaces left between the leaflets.
    for k in range(3):
        a = [-.6, .08, .77][k]+u(-.25,.21)
        x, y = u(-3,1), 0
        length = u(20,39)
        dx, dy = cos(a)*length, sin(a)*length
        path('M0 0q'+pt(dx*.54,dy*.42)+' '+pt(dx,dy),90 if dark else 68,1.2)
        for i in range(6):
            f = (i+u(.4,.9))/6
            px, py = x+dx*f, y+dy*f
            for side in (1,-1):
                tilt = a+side*u(.5,1.4)
                size = u(4,10)
                tx, ty = px+cos(tilt)*size, py+sin(tilt)*size
                line(px,py,tx,ty,67,.8)
                leaf(tx,ty, tilt+u(-.28,.29),u(5,11),u(57,98) if dark else u(32,74))
                if r()<.73:
                    leaf((px+tx)*.5,(py+ty)*.5,tilt+side*1.1,u(4,8),u(49,94) if dark else u(25,72))
                if r()<.44:
                    leaf(tx,ty,tilt-side*.97,u(5,8),u(65,97) if dark else u(54,81))


def bough(tone):
    # Light strikes each crown from the upper left. Broken contours and
    # small cuts in the shadow make the impression porous at high resolution.
    d = scallop(0,0,38,27,62,.125)
    path(d, tone+14,.86,tone)
    for i in range(30):
        a = i*2*pi/30
        x, y = cos(a)*32, sin(a)*21
        t = tone+((sin(a)+cos(a)*.34)*17)+u(-9,9)
        path(scallop(x,y,u(6,13),u(7,12),18,.21),t+16,.89,t)
    for i in range(110):
        x = u(-40,40)
        y = u(-1,1)*sqrt(1-(x/40)**2)*29
        t = tone+u(-9,17)+y*.59+x*.14
        path(f'M{pt(x,y)}q-1-5 4-7q2-2 2 2l3-3l1 4l4-3q0 6-6 8q-1 2-8-1',t+16,.85,t-7)
    for j in range(6):
        signs = -1 if j%2 else 1
        d = []
        for i in range(40):
            x = u(-41,41)
            y = u(-1,1)*sqrt(1-(x/41)**2)*28
            tilt = u(-5,-1)
            d.append('M'+pt(x,y)+'q'+pt(tilt,u(-2,4))+' '+pt(tilt-2,u(3,7)))
        path(''.join(d),tone+signs*u(17,37),u(.6,1.45))


def crown(x, y, w, h, factor=1, dark=1, count=55):
    group(opacity=dark)
    for i in range(count):
        a = u(0,2*pi)
        scale = u(.42,1.03)*factor
        z = sqrt(r())
        xx = x+cos(a)*w*z
        yy = y+sin(a)*h*z
        value = min(7, max(0, int((.5+sin(a)*z*.27+cos(a)*.08+u(-.23,.23))*8)))
        stamp('crown'+str(value),xx,yy,scale,scale*u(.72,1.3),u(-32,27))
    end()


def wood(points, radius, shade=79):
    """Irregular taper along a branch centreline, engraved in the grain direction."""
    lengths = []
    for k, (p, q) in enumerate(zip(points,points[1:])):
        a = math.atan2(q[1]-p[1],q[0]-p[0])+pi/2
        dist = math.dist(p,q)
        steps = max(2,round(dist/7))
        for j in range(steps):
            s = j/steps
            t = 1-(k+s)/(len(points)-1)
            xx, yy = [l+(m-l)*s+u(-1.5,1.5) for l,m in zip(p,q)]
            width = radius*(.055+t**.82)*u(.88,1.12)
            lengths.append((xx,yy,cos(a)*width,sin(a)*width))
    def at(p, d):
        x,y,dx,dy = p
        return pt(x+dx*d,y+dy*d)
    coords = [at(p,1) for p in lengths]+[pt(*points[-1])]+[at(p,-1) for p in lengths[::-1]]
    path('M'+' '.join(coords)+'Z',shade+14,max(.76,radius*.078),shade-13)
    for k in range(int(radius*1.62)):
        lo = int(r()*len(lengths)*.76)
        hi = min(len(lengths), lo+rng.randint(4,18))
        d = u(-.91,.91)
        path('M'+' '.join(at(p,d+u(-.085,.085)) for p in lengths[lo:hi]),
             u(23,55) if d<-.33 else u(56,100),u(.5,1.8))


def branch(x, y, angle, length, level, size=1):
    a = angle + u(-.24,.24)
    dx,dy = length*cos(a),length*sin(a)
    mid = x+dx*.48+u(-7,7), y+dy*.48+u(-7,7)
    x1,y1 = x+dx, y+dy
    path('M'+pt(x,y)+'Q'+pt(*mid)+' '+pt(x1,y1),u(63,95),max(.75,length*.052))
    if level:
        for side in (-1,1):
            branch(x1,y1,a+side*u(.22,.71),length*u(.56,.82),level-1,size)
        if level>1 and r()<.61:
            branch(*mid,a+pick([-1,1])*u(.57,1.21),length*.56,level-1,size)
    else:
        for j in range(rng.randint(2,5)):
            stamp('sprig'+str(rng.randrange(12)),x1+u(-4,4),y1+u(-4,4),size*u(.64,1.31),
                  angle=(a+u(-1.52,1.52))*180/pi)


def oak():
    group('east-oak')
    crown(1755,350,229,267,1.85,.81,164)
    crown(1620,397,127,144,1.14,.97,92)
    wood([(1751,777),(1731,740),(1746,705),(1722,690),(1728,621),(1701,531),(1710,436),(1683,366),(1679,230)],36,91)
    wood([(1708,538),(1673,500),(1639,450),(1588,399),(1497,366)],16,87)
    wood([(1719,604),(1759,526),(1789,402),(1836,337)],17,84)
    wood([(1723,649),(1689,617),(1662,566),(1605,525),(1580,472)],9,87)
    wood([(1673,505),(1639,495),(1599,469),(1527,460)],8,86)
    for x,y,a,ln in [(1610,522,2.95,74),(1558,454,3.53,62),(1617,419,4.1,80),(1530,366,3.46,68),
                     (1597,317,3.3,83),(1563,209,3.4,56),(1606,173,3.55,80),(1661,507,1.86,46),
                     (1783,493,2.08,60),(1588,352,3.23,67)]:
        branch(x,y,a,ln,2,.84)
    crown(1644,284,116,158,1.11,.91,89)
    crown(1799,205,148,178,1.22,.98,79)
    crown(1768,442,68,135,1.1,.93,65)
    for x,y,a,ln in [(1572,360,2.61,62),(1613,264,2.98,58),(1667,270,3.48,80),
                     (1753,128,3.46,80),(1680,321,2.12,70),(1780,450,2.45,54)]:
        branch(x,y,a,ln,3,.74)
    end()


def canopy():
    group('overhanging-branches', 'translate(-54 -25) scale(1 .92)')
    wood([(1080,-105),(946,-53),(843,-38),(780,3),(643,45),(549,75),(456,72),(329,116)],17,83)
    wood([(795,-4),(752,37),(727,84),(644,118),(628,166),(570,198)],12)
    wood([(750,26),(826,48),(911,40),(1043,71)],7)
    wood([(646,43),(558,13),(491,32),(338,10)],9)
    wood([(843,-38),(790,66),(754,126),(703,178)],7)
    for x,y,a,ln,lv in [
        (549,75,2.64,84,3),(432,80,3.09,82,2),(662,35,3.26,87,3),(470,32,2.8,68,3),
        (373,15,3.19,68,3),(615,57,2.63,65,2),(611,176,2.16,70,2),(642,110,2.92,68,2),
        (730,84,1.46,69,2),(823,48,.45,63,2),(889,42,-.39,73,2),(876,-29,2.55,63,2),
        (913,-16,.14,72,2),(513,80,3.27,77,2),(699,21,3.34,106,3),(734,128,2.32,51,2)]:
        branch(x,y,a,ln,lv,.89)
    end()


def distance():
    group('sky')
    for j in range(10):
        d = []
        for k in range(210):
            x,y = u(-90,W),u(0,462)
            length=u(22,240)
            d.append(f'M{pt(x,y)}q{pt(length*.42,u(-4,4))} {pt(length,u(-1,1))}')
        path(''.join(d),u(6,17),u(.47,.86))
    for x,y,a,b in [(240,257,180,22),(812,234,176,29),(274,184,115,15),(925,142,103,16),
                    (10,281,166,27),(1424,213,112,12),(737,308,250,22)]:
        for i in range(12):
            xx = x+u(-a,a)
            size = r()*.45+.1
            yy = y+u(-b,b)*size
            path(scallop(xx,yy,a*size,b*size*1.5,37,.17),None,1,0)
        for i in range(54):
            xx = x+u(-a,a)
            yy = y+u(.1,1.45)*b
            line(xx,yy,xx+u(5,65),yy+u(-1,1),u(8,22),u(.5,1.2))
    for x,y,s in [(856,262,1),(895,239,.64),(832,285,.61),(921,266,.48)]:
        group(transform=f'translate({x} {y}) scale({s}) rotate(-9)')
        path('M-15-4Q-3-8 0 1Q6-9 16-6Q6-6 0 4Q-4-3-15-4',78,1.2,64)
        end()
    end()
    group('distant-hills')
    for j, (baseline, fade) in enumerate([(389,.23),(442,.41),(494,.52)]):
        group(opacity=fade)
        pts = []
        phase = j*2.81
        for x in range(-20,1850,4):
            y = baseline+51*sin(x/146+phase)+13*sin(x/29+phase)+7*sin(x/12)+u(-5,5)
            pts.append((x,y))
        path('M'+' '.join(pt(*p) for p in pts)+'V670H-20Z',45,1.4,27)
        for x,y in pts:
            line(x,y,x-23,640,40,u(1,2.5))
            if x<740 and r()<.47:
                stamp('crown'+str(rng.randint(1,5)),x,y+u(-5,33),u(.5,1.26))
        end()
    crown(230,568,302,74,1.36,.43,117)
    end()


def grounds():
    group('terrace')
    path('M-5 620Q822 577 1810 623V901H-5Z',55,1.2,6)
    for y in [623,654,689,720,739,787,824,872]:
        horizontal(-20,y,1830,26,3.4,37,1.2,.21)
    for z in range(5):
        d = []
        for k in range(529):
            x = u(-80,1840)
            y = u(641,890)
            d.append('M'+pt(x,y)+'q'+pt(u(6,25),u(-2,2))+' '+pt(u(19,124),u(-3,3)))
        path(''.join(d),u(25,48),u(.8,1.65))
    path('M166 894Q598 791 1036 730L1325 670L1544 663Q1283 777 958 901Z',55,1.3,3)
    for i in range(470):
        x=u(275,1432)
        y=u(800,900)-(x-267)*.15
        line(x,y,x+u(6,126),y-u(0,9),u(10,31),u(.6,1.8))
    for i in range(4):
        d=[]
        for k in range(780):
            x, y = u(-20,1810), u(670,900)
            if 488 + (850-y)*3.6 < x < 1080+(850-y)*2.4:
                continue
            h = u(.45,5.3)*(1+(y-670)/108)
            d.append('M'+pt(x,y)+'q'+pt(-.16*h,-.66*h)+' '+pt(u(-1,1)*h,-h))
        path(''.join(d),u(36,63),u(.68,1.31))
    end()


def foreground():
    group('garden')
    shade()
    for k in range(5):
        x, y = [(-45,702),(500,690),(904,708),(1430,688),(1683,763)][k]
        for i in range(14):
            line(x-u(0,175),y+u(-1,18),x+u(4,200),y+u(0,6),u(37,73),u(1,2.2))
    for x,y,a,b,s,light,num in [
        (129,592,141,75,1.1,.7,75),(341,532,151,96,1.5,.8,91),(452,565,96,110,1.17,.86,80),
        (569,621,73,53,1.07,.88,54),(765,605,60,42,.95,.93,42),(821,655,73,34,.84,.94,39),
        (455,660,173,24,.88,.9,52),(925,671,38,17,.63,1,29),(1302,685,27,19,.53,.9,24),
        (1363,664,37,32,.77,.91,33),(1458,655,51,21,.7,.97,31),(1520,643,32,16,.56,.87,26),
        (1655,683,64,33,.98,.93,36),(1760,730,89,47,.96,1,60),(-18,714,171,32,1.04,.84,59)]:
        crown(x,y,a,b,s,light,num)
    for x,y,a,s in [(145,701,3.99,.94),(275,663,3.91,.85),(249,679,4.55,1.03),
                    (400,656,4.67,.87),(533,683,4.34,.66),(1730,733,4.36,.89),
                    (1715,684,4.16,.77),(1667,680,3.86,.69)]:
        branch(x,y,a,52,2,s)
    # Ground the garden in the terrace with clumps of shadow at the roots.
    for x,y,a in [(38,753,143),(302,691,190),(521,690,108),(814,703,97),
                  (1355,693,80),(1564,677,83),(1694,754,126)]:
        for _ in range(36):
            xx = x + u(-a,a)
            yy = y + u(-5,9) - abs(x-xx)*.028
            stamp('crown'+str(rng.randrange(3,8)),xx,yy,u(.23,.6),u(.16,.38))
            line(xx,yy+10,xx+u(11,70),yy+u(11,15),u(27,82),u(.6,2))
    end()


def shade():
    for x,y,a,b in [(80,744,211,43),(465,694,333,31),(778,704,203,18),
                    (1495,680,221,28),(1668,755,253,38),(1918,799,413,44)]:
        for i in range(7):
            d = []
            for j in range(46):
                phase = u(-pi,pi)
                dx, dy = a*cos(phase)*r(), b*sin(phase)*r()
                point = pt(x+dx,y+dy)
                d.append('M'+point+'l'+pt(u(9,96),u(-3,2)))
            path(''.join(d),u(34,74),u(.76,1.9))


def hatching():
    # Tiny varied cuts in stone, open grass and weathered areas.
    group('surface-cuts')
    for i in range(5):
        d = []
        for _ in range(1470):
            x,y = u(520,1481),u(296,696)
            if y < max(410-.082*(x-891), 288+abs(x-1155)*.36) and y < 480-.082*(x-490):
                continue
            d.append('M'+pt(x,y)+'l'+pt(u(1,5),u(-2,.4)))
        path(''.join(d),pick([10,32,73,55]),u(.32,.87))
    for i in range(8):
        d = []
        for _ in range(340):
            x,y = u(-52,W),u(724,901)
            if 542+(850-y)*3.7 < x < 1003+(850-y)*2.4:
                continue
            d.append('M'+pt(x,y)+'l'+pt(u(4,46),u(-5,1)))
        path(''.join(d),pick([15,32,73,55]),u(.49,1.25))
    end()


def draw():
    global sheet, put
    rng.seed(214)
    sheet = Sheet(W,H,'The Reading Room', PAPER,
                  'An imagined library with a copper dome, a book carved into its pediment and two oaks.')
    put = sheet.add
    for fn in (baluster, urn, casement, sash, column):
        symbol(fn.__name__, fn)
    for i in range(8):
        symbol('crown'+str(i), bough, 28+i*6)
    for i in range(12):
        symbol('sprig'+str(i), sprig, i%3)
    put('<g stroke-linecap="round" stroke-linejoin="round">')
    distance()
    rng.seed(613)
    grounds()
    rng.seed(606)
    library()
    hatching()
    rng.seed(1809)
    oak()
    rng.seed(317)
    foreground()
    rng.seed(2207)
    canopy()
    end()
    return sheet


def build():
    svg = draw().svg()
    path = BRAND/'illustration/reading-room.svg'
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(svg, encoding='utf-8', newline='\n')
    # The impression uses one ink. Keep all 256 tonal steps without three
    # independent RGB noise channels in the high-resolution PNG.
    im = raster(svg, 4500).convert('L')
    a, b = (round(.299*rgb[0]+.587*rgb[1]+.114*rgb[2]) for rgb in (steel, paper))
    palette = [round(s+(p-s)*max(0, min(1,(i-a)/(b-a)))) for i in range(256)
               for s,p in zip(steel,paper)]
    im.putpalette(palette)
    save_png(im, path.with_suffix('.png'))
    return im


if __name__ == '__main__':
    build()
