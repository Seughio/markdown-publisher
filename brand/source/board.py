"""Studio reference sheets. Compose the original drawings and rasterized page proofs."""
from PIL import Image
import covers
from editions import check_samples
from explain import before, workflow, arrow
from gallery import shelf
from icons import icon, navigation
from identity import mark, lockup, compact_lockup
from printshop import INK, TEAL, SLATE, ACCENT, PAPER, RULE, SOFT, WEB, BRAND, Sheet


def insert(s, child, x, y, width, clip=True):
    """Keep type as paths and the placed page renders at source resolution."""
    k=width/child.w
    attrs=''
    if clip:
        key='placed-'+str(len(s.body))
        s.defs[key]=f'<clipPath id="{key}"><rect width="{child.w}" height="{child.h}"/></clipPath>'
        attrs=f' clip-path="url(#{key})"'
    for name,content in child.defs.items():
        if name in s.defs and s.defs[name] != content:
            raise ValueError('Conflicting drawing definition '+name)
        s.defs[name]=content
    s.add(f'<g transform="translate({x} {y}) scale({k})"{attrs}>')
    s.add('\n'.join(child.body))
    s.add('</g>')
    return child.h*k


def left(s):
    x,edge=44,597
    s.line(640,0,640,1626,'#D5DDDB',1.5)
    s.type('Markdown Publisher',x-2,78,53,'display',660,INK,-.017,max_width=556)
    s.type('Brand identity and publication design',x,125,28,'serif',460,SOFT,-.01)
    def section(y,heading):
        s.line(x,y,edge,y,RULE,1.7)
        s.type(heading,x,y+47,26,'sans',685,INK,-.012,opsz=15)
    section(163,'Logo and variants')
    lockup(s,44,257,551)
    s.rect(65,458,102,102,INK,'rx="16"')
    mark(s,78,485,76,PAPER,'avatar')
    mark(s,209,477,97,INK)
    s.line(351,476,351,542,RULE,1.3)
    compact_lockup(s,385,482,198)
    section(602,'Colour palette')
    for i,(label,code) in enumerate([('Ink',INK),('Teal',TEAL),('Slate',SLATE),('Accent',ACCENT),('Paper',PAPER)]):
        xx=x+114*i
        opt=f'rx="7"'+(f' stroke="{RULE}" stroke-width="1.5"' if i==4 else '')
        s.rect(xx,678,97,68,code,opt)
        s.type(label,xx+48.5,783,20.5,'sans',620,INK,align='middle',opsz=14)
        s.type(code,xx+48.5,811,18,'sans',510,SOFT,.02,'middle',opsz=14)
    section(850,'Typography')
    for j,(title,face,weight,use) in enumerate([
            ('Playfair Display','display',650,'Brand name and display titles'),
            ('Source Serif 4','serif',515,'Narrative and reading text'),
            ('Inter','sans',570,'Labels and instructions')]):
        y=962+88*j
        s.type('Aa',106,y+24,61 if j<2 else 54,face,weight,INK,-.023,'middle')
        s.type(title,188,y,31 if j<2 else 28,face,weight,INK,-.01)
        s.type(use,189,y+34,22,'sans',455,SOFT,.003,opsz=15,max_width=410)
        if j<2:
            s.line(188,y+53,edge,y+53,'#DCE1DF',1.2)
    section(1211,'Iconography')
    for i,(glyph,caption) in enumerate([('book','Publish'),('layouts','Layouts'),('skill','Skill'),
                                         ('verify','Verify'),('terminal','CLI')]):
        cx=94+i*113
        icon(s,glyph,cx-23,1300,46)
        s.type(caption,cx,1384,20,'sans',545,INK,align='middle')
    section(1427,'Brand statement')
    s.rect(44,1514,5,68,ACCENT)
    s.type('Editorial elegance. Engineering precision.',69,1558,30,'italic',495,
           INK,-.014,opsz=32,max_width=535)


def routes(s,x,y,w,h):
    s.rect(x,y,w,h,'#E9EFED','rx="12"')
    s.type('One engine, two routes',x+42,y+62,32,'italic',530,INK,-.012,opsz=32)
    s.type('From manuscript to PDF',x+44,y+101,24,'serif',450,SOFT)
    s.line(x+438,y+27,x+438,y+h-27,'#C5D2CF',1.4)
    # Both routes converge on a single printing engine.
    for row,(name,origin) in enumerate([('CLI','Markdown'),('Agent','Markdown + intent')]):
        yy=y+47+row*55
        s.type(name,x+490,yy+8,20,'sans',655,ACCENT)
        s.type(origin,x+616,yy+9,24,'sans',560,INK)
        arrow(s,x+865,yy,x+(1198 if row==0 else 908),TEAL,2)
    icon(s,'skill',x+937,y+81,42)
    s.type('Agent Skill',x+1000,y+111,23,'sans',580,INK)
    arrow(s,x+1141,y+102,x+1198,TEAL,2)
    icon(s,'engine',x+1233,y+42,65)
    s.type('mdpub',x+1314,y+83,25,'sans',615,INK)
    arrow(s,x+1432,y+74,x+1497,TEAL,2)
    icon(s,'pdf',x+1522,y+44,57)
    s.type('PDF',x+1595,y+83,25,'sans',615,INK)


def identity_sheet():
    s=Sheet(2400,1652,'Markdown Publisher · Brand identity and publication design',PAPER,
            'Book, lettering, colour, type specimens, pictograms, a library engraving and six real publications.')
    left(s)
    insert(s,covers.hero(),642,0,1758,clip=False)
    for j,button in enumerate(('start','layouts','guide')):
        insert(s,navigation(button),702+j*242,736,224)
    s.line(698,821,2348,821,RULE,1.35)
    insert(s,shelf(),643,829,1756)
    routes(s,687,1481,1670,147)
    return s


def applications():
    s=Sheet(2400,1652,'Markdown Publisher · Applications',PAPER,
            'Social preview, phone layout, illustration detail, source comparison and publishing workflow.')
    s.type('Markdown Publisher',54,85,55,'display',660,INK,-.017)
    s.type('Applications',625,85,46,'italic',450,SOFT,-.006,opsz=40)
    s.type('OPEN SOURCE PUBLISHING',2342,76,23,'sans',620,SOFT,.15,'end')
    s.line(58,125,2342,125,RULE,1.6)
    s.line(58,125,222,125,ACCENT,3)
    def label(x,y,n,txt):
        s.type(n,x,y,22,'sans',570,ACCENT,.04)
        s.type(txt,x+58,y,28,'sans',630,INK,-.014)
    label(58,190,'01','Social preview')
    label(1211,190,'02','Narrow screens')
    label(1834,190,'03','Illustration detail')
    for xx,ww in [(58,1092),(1211,511),(1834,508)]:
        s.rect(xx-1.5,231,ww+3,549,'none',f'stroke="{RULE}" stroke-width="1.6"')
    insert(s,covers.social(),58,232,1092)
    insert(s,covers.narrow(),1211,232,511)
    crop=Image.open(BRAND/'illustration/reading-room.png').crop((2274,0,3728,1563))
    s.image(crop,1834,232,508,546,'The Reading Room · Lantern and portico')
    s.line(58,852,2342,852,RULE,1.5)
    label(58,924,'04','Markdown and its printed page')
    label(1211,924,'05','From source to PDF')
    s.line(1174,904,1174,1582,RULE,1.6)
    insert(s,before(),36,982,1105)
    insert(s,workflow(),1184,996,1180)
    s.type('Small-Signal Impedance Note',64,1478,35,'italic',475,INK,opsz=35)
    s.type('Research Paper    /    Journal',66,1533,24,'sans',530,SOFT)
    s.line(58,1596,2342,1596,RULE)
    return s


def standards():
    """Lockups at comparable scales and a row of icons on the 48-unit grid."""
    from icons import ART
    from identity import signature
    from studies import measure

    s = Sheet(1920, 1380, 'Markdown Publisher · Identity standards', PAPER,
              'The two-colour and reverse signatures, clear space, small drawings and icons.')
    s.type('Markdown Publisher',62,94,59,'display',660,INK,-.017)
    s.type('The open book',687,94,48,'italic',460,SOFT,-.011,opsz=38)
    s.type('IDENTITY STANDARDS',1856,91,21,'sans',620,SOFT,.16,'end')
    s.line(64,138,1856,138,RULE,1.6)
    s.line(64,138,260,138,ACCENT,3)

    def caption(x,y,n,txt):
        s.type(n,x,y,20,'sans',600,ACCENT,.04)
        s.type(txt,x+50,y,28,'sans',625,INK,-.015,opsz=18)
    caption(64,204,'01','Full signature')
    caption(994,204,'02','Reversed signature')
    s.rect(991,238,865,316,INK)
    lockup(s,120,288,754)
    lockup(s,1046,288,754,PAPER)
    s.line(64,599,1856,599,RULE,1.5)
    caption(64,660,'03','Proportion and clear space')
    caption(994,660,'04','Horizontal signature')
    insert(s,measure(),50,714,875)
    s.line(956,643,956,1064,RULE,1.6)
    insert(s,signature(),1002,709,824)
    s.line(991,866,1856,866,RULE,1.6)
    caption(994,924,'05','Compact')
    caption(1450,924,'06','Avatar')
    caption(1690,924,'07','Small')
    compact_lockup(s,994,963,338)
    s.rect(1482,950,126,126,INK)
    mark(s,1497.75,983,94.5,PAPER,'avatar')
    mark(s,1702,965,147,None,'micro')
    s.line(64,1121,1856,1121,RULE,1.6)
    caption(64,1183,'08','Pictograms')
    s.type('48-unit grid',1856,1184,25,'italic',455,SOFT,align='end')
    for j,key in enumerate(ART):
        cx = 132 + j*150
        icon(s,key,cx-31,1235,62)
        s.type('PDF' if key=='pdf' else key.title(),cx,1340,20,'sans',530,INK,align='middle')
    return s


def build():
    check_samples()
    for name,art in [('board',identity_sheet()),('applications',applications())]:
        target=WEB/(name+'.png')
        img=art.export(name,4800,png=target)
        covers.optimize(img,target)
    standards().export("standards",3840,png=WEB/"standards.png")


if __name__=='__main__':
    build()
