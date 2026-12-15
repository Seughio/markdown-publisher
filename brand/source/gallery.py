"""Six profile specimens and ten layout plates, all from audited PDF pages."""
from PIL import Image, ImageDraw, ImageFilter
from editions import CASES, PROFILES, NOTES, check_samples, crop, page
from printshop import WEB, INK, PAPER, SLATE, SOFT, ACCENT, RULE, Sheet, save_png

# The fourth number is a height measured in *page widths*, as are x and y.
# Trim only the printed area of each one-page example. The full page appears
# to the left, with a copper locator showing the precise bounds of the detail.
WINDOW = {
    'academic-textbook': (.086,.058,.83,.293),
    'academic-annotated': (.037,.053,.933,.245),
    'academic-review': (.065,.061,.87,.329),
    'technical-engineering-review': (.031,.201,.938,.395),
    'technical-publication': (.028,.196,.944,.257),
    'editorial-essay': (.12,.282,.76,.39),
    'consulting-report': (.052,.278,.896,.47),
    'developer-docs': (.037,.189,.926,.355),
    'research-journal': (.052,.199,.47,.30),
    'research-review': (.053,.235,.895,.46),
}
# The view for each profile in the smaller cover index.
INDEX = [
    ('academic-review',(.070,.066,.864,.333504),'Study cues and practice','学术笔记','复习提示与练习'),
    ('technical-engineering-review',(.042,.229,.916,.353576),'Test conditions and results','技术报告','试验条件与结果'),
    ('editorial-essay',(.054,.296,.892,.3443),'Prose and quotations','评论文章','段落节奏与引文'),
    ('consulting-report',(.077,.124,.846,.326556),'Metrics for a decision','咨询报告','决策所需的关键指标'),
    ('developer-docs',(.055,.193,.89,.34354),'Commands and responses','开发者文档','命令与示例输出'),
    ('research-review',(.069,.368,.862,.33273),'Terms and comparisons','研究论文','术语与文献比较'),
]


def proof(s, im, x, y, w, h, name, keyline='#D7DCDA', strength=1):
    """A contact shadow sits underneath the crop. No overlays on the text."""
    pad=25
    layer = Image.new('RGBA',(round((w+pad*2)*1.3),round((h+pad*2)*1.3)))
    for dx,dy,blur,alpha in [(2,6,8,19),(0,2,2.5,16)]:
        field=Image.new('L',layer.size)
        ImageDraw.Draw(field).rectangle(tuple(round(a*1.3) for a in
                                   (pad+dx,pad+dy,pad+dx+w,pad+dy+h)),fill=round(alpha*strength))
        shade=Image.new('RGBA',layer.size,(35,58,64,255))
        shade.putalpha(field.filter(ImageFilter.GaussianBlur(blur*1.3)))
        layer.alpha_composite(shade)
    # Discard alpha concealed by the page.
    ImageDraw.Draw(layer).rectangle(tuple(round(a*1.3) for a in
                                  (pad+2,pad+2,pad+w-2,pad+h-2)),fill=(0,0,0,0))
    s.image(layer,x-pad,y-pad,w+pad*2,h+pad*2,'Contact shadow')
    s.rect(x-.7,y-.7,w+1.4,h+1.4,keyline)
    s.image(im,x,y,w,h,name)


def heading(s,x,y,title,italic,right,width,zh=False):
    if zh:
        used=s.type(title,x,y,39,'song',400,INK,0)
        s.type(italic,x+used+22,y-2,27,'hei-light',400,SOFT,.03)
    else:
        used=s.type(title,x,y,43,'display',630,INK,-.018)
        s.type(italic,x+used+24,y,36,'italic',450,SOFT,-.008,opsz=32)
    s.type(right,x+width,y-3,18,'sans',620,SOFT,.12,'end')
    s.line(x,y+29,x+width,y+29,RULE,1.3)
    s.line(x,y+29,x+105,y+29,ACCENT,3)


def overview(zh=False, mobile=False):
    cols = 2 if mobile else 3
    rows = 6//cols
    pad,gap = (33,27) if mobile else (50,42)
    width = 944 if mobile else 1536
    w = (width-2*pad-(cols-1)*gap)/cols
    h = w*.386
    stride = 316 if mobile else 333
    top = 139
    s = Sheet(width,top+rows*stride-18,'Six document profiles · Ten layouts',PAPER,
              'Cropped samples for study, assessment, essays, decisions, software and research.')
    title,tag = ('六类文档','十种出版布局') if zh else ('Six document profiles','Ten layouts')
    heading(s,pad,75,title,tag,'01  —  06' if mobile else 'PUBLICATION GALLERY',width-2*pad,zh)
    for i,(name,region,reading,cn,reading_cn) in enumerate(INDEX):
        c = CASES[name]
        pid = c['profile']
        x=pad+(i%cols)*(w+gap)
        y=top+(i//cols)*stride
        s.type(f'{i+1:02d}',x,y+24,21 if not mobile else 24,'sans',570,ACCENT,.02)
        if zh:
            s.type(cn,x+50,y+25,30,'hei',500,INK)
        else:
            s.type(PROFILES[pid],x+48,y+25,30 if not mobile else 32,'display',620,INK,-.01)
        count=sum(1 for item in CASES.values() if item['profile']==pid)
        if not mobile:
            if zh:
                s.type(str(count)+' 种布局',x+w,y+23,19,'hei-light',400,SOFT,align='end')
            else:
                s.type(str(count)+(' layouts' if count>1 else ' layout'),x+w,y+24,19,'sans',510,SOFT,align='end')
        proof(s,crop(name,region,round(w*2.2)),x,y+53,w,h,name)
        if zh:
            s.type(reading_cn,x,y+h+94,23 if not mobile else 26,'hei-light',400,INK,.02,max_width=w)
        else:
            s.type(reading,x,y+h+95,24 if not mobile else 26,'serif',438,INK,-.005,max_width=w)
        if i//cols<rows-1:
            s.line(x,y+stride-31,x+w,y+stride-31,RULE)
    return s


# A whole-page comparison of six original articles. The technical and
# research pages read together, as do the operations brief and the essay.
SELECTION = (
    ('measure', '学术笔记', 'Worked examples', '循序讲解与推导'),
    ('colour', '技术报告', 'Contrast checks', '核对色彩对比度'),
    ('reduction', '研究论文', 'Equations and data', '公式与数据'),
    ('covers', '咨询报告', 'Decisions and metrics', '指标与决策'),
    ('the-library', '评论文章', 'Prose and quotations', '叙述与引文'),
    ('field-guide', '开发者文档', 'Commands and output', '命令与输出'),
)


def sheet_page(s, name, x, y, w, scale=2.1):
    im = page(name)
    h = w*im.height/im.width
    thumb = im.resize((round(w*scale),round(h*scale)),Image.Resampling.LANCZOS)
    proof(s, thumb, x,y,w,h,NOTES[name]['title'])
    return h


def shelf(zh=False,mobile=False):
    cols = 2 if mobile else 6
    width,margin,gap = (1040,37,38) if mobile else (1920,51,27)
    top = 150 if mobile else 155
    w = (width-2*margin-gap*(cols-1))/cols
    stride = w*1.4142 + (204 if mobile else 179)
    s = Sheet(width,round(top+stride*(6//cols)-(9 if mobile else 4)),
              'Six profiles · Actual pages from the illustrated notes', PAPER)
    title,tag=('六类文档','十种出版布局') if zh else ('Six document profiles','Ten layouts')
    heading(s, margin,81,title,tag,'01  —  06' if mobile else 'PUBLICATION GALLERY',width-2*margin,zh)
    for i,(name,cn,reading,subtitle) in enumerate(SELECTION):
        record=NOTES[name]
        prof=record['profile']
        x,y=margin+(i%cols)*(w+gap),top+stride*(i//cols)
        h=sheet_page(s,name,x,y,w)
        cx=x+w*.5
        title=cn if zh else PROFILES[prof]
        s.type(title,cx,y+h+(52 if mobile else 47), (36 if mobile else 29) if zh else (37 if mobile else 28),
               'hei' if zh else 'sans',500 if zh else 675,INK,-.018,align='middle',max_width=w+7,opsz=15)
        count=sum(v['profile']==prof for v in CASES.values())
        label=(str(count)+' 种布局') if zh else str(count)+(' layouts' if count>1 else ' layout')
        sub = subtitle if zh else reading
        s.type(sub,cx,y+h+(100 if mobile else 88), (31 if mobile else 23) if zh else (32 if mobile else 24),
               'hei-light' if zh else 'serif',400 if zh else 455,SOFT,-.01,align='middle',max_width=w+2)
        s.type(label,cx,y+h+(144 if mobile else 130),29 if mobile else 22,
               'hei' if zh else 'sans',500 if zh else 590,ACCENT,.02,align='middle')
    return s


def folio():
    """Full edition of the ten published designs. Order follows the registry."""
    cols, width, top, stride, margin, gap = 5,2400,185,770,65,44
    w=(width-2*margin-(cols-1)*gap)/cols
    s=Sheet(width,1690,'Design notes · The ten printed layouts',PAPER)
    heading(s,margin,92,'Design notes','All ten layouts','MARKDOWN PUBLISHER',width-2*margin)
    for i,(name,note) in enumerate(NOTES.items()):
        x,y=margin+(i%cols)*(w+gap),top+(i//cols)*stride
        h=sheet_page(s,name,x,y,w,1.8)
        s.type(f'{i+1:02d}',x,y+h+52,24,'sans',530,ACCENT,.015)
        s.type(PROFILES[note['profile']],x+54,y+h+52,31,'display',620,INK,-.01,max_width=w-54)
        label=note['layout'].replace('-',' ').title()
        s.type(label,x+54,y+h+96,29,'italic',470,SOFT,-.01,max_width=w-54)
    return s


def layout_plate(name):
    c=CASES[name]
    layout=c['layout'].replace('-',' ').title()
    profile=PROFILES[c['profile']]
    x,y,w,h=WINDOW[name]
    width=1440
    right=1080 if name!='research-journal' else 830
    hh=round(right*h/w)
    height=max(562,hh+213)
    s=Sheet(width,height,profile+' / '+layout,PAPER,'Page 1 and a magnified detail of its typesetting.')
    idx=list(CASES).index(name)+1
    s.type(f'{idx:02d}',48,71,30,'italic',560,ACCENT)
    s.line(107,42,107,78,SLATE)
    used=s.type(profile,136,73,35,'display',660,INK,-.008)
    s.type('/  '+layout,155+used,73,34,'italic',470,INK,-.006,opsz=30)
    s.type('PAGE  01',1392,68,18,'sans',590,SOFT,.15,'end')
    s.line(48,108,1392,108)
    s.line(48,108,180,108,ACCENT,2.5)
    # Keep the reference page visible even with a very wide detail.
    center=126+(height-145)/2
    full=min(224,(height-197)/1.4142)
    full_h=full*page(name).height/page(name).width
    left = (width-right-48)/2+10
    x0,y0=left-full/2,center-full_h/2
    thumb=page(name).resize((round(full*2.2),round(full_h*2.2)),Image.Resampling.LANCZOS)
    proof(s,thumb,x0,y0,full,full_h,name+' · page 1')
    xx,yy,ww,hh0=x0+x*full,y0+y*full,w*full,h*full
    s.rect(xx,yy,ww,hh0,'none',f'stroke="{ACCENT}" stroke-width="1.7"')
    dest = width-right-48
    # A short leader points from the locator to the enlarged extract.
    s.line(xx+ww,yy+hh0/2,dest-15,yy+hh0/2,ACCENT,1.4)
    s.add(f'<circle cx="{dest-15}" cy="{yy+hh0/2}" r="3" fill="{ACCENT}"/>')
    proof(s,crop(name,(x,y,w,h),round(right*1.6)),dest,center-hh/2,right,hh,name+' · detail')
    return s


def mobile_plate(name):
    """Fill the narrow column with just the same detail. The image links to the PDF."""
    c = CASES[name]
    x, y, w, h = WINDOW[name]
    layout = c['layout'].replace('-', ' ').title()
    ordinal = list(CASES).index(name)+1
    width, inset = 756, 20
    body = width-2*inset
    height = round(body*h/w)
    s = Sheet(width, height+133, PROFILES[c['profile']]+' / '+layout, PAPER,
              'Magnified passage from the first printed page.')
    s.type(f'{ordinal:02d}',inset+2,55,32,'italic',540,ACCENT)
    s.line(inset+56,28,inset+56,58,SLATE,1.5)
    s.type(layout,inset+82,56,34,'display',630,INK,-.01,max_width=480)
    s.type('PAGE  01',width-inset,52,22,'sans',580,SOFT,.09,'end')
    s.line(inset,78,width-inset,78,RULE,1.5)
    s.line(inset,78,inset+92,78,ACCENT,3)
    proof(s,crop(name,(x,y,w,h),body*2),inset,106,body,height,name+' · detail')
    return s


def export_sheet(s,stem,w,subdir='artwork',aa=1):
    out=WEB/(('gallery/' if subdir=='gallery' else '')+stem+'.png')
    out.parent.mkdir(parents=True,exist_ok=True)
    return s.export(subdir+'/'+stem,w,aa=aa,png=out)


def build():
    check_samples()
    if set(CASES) != set(WINDOW):
        raise ValueError("Choose a detail for each layout.")
    for zh in (False,True):
        for mobile in (False,True):
            suffix=('-mobile' if mobile else '')+('-zh' if zh else '')
            export_sheet(overview(zh,mobile),'details'+suffix,1416 if mobile else 2304)
            export_sheet(shelf(zh,mobile),'gallery'+suffix,1560 if mobile else 3072)
    folio().export('gallery/folio',3600,png=WEB/'press'/'folio.png')
    for name in NOTES:
        p=page(name)
        thumb=p.resize((1440,round(1440*p.height/p.width)),Image.Resampling.LANCZOS)
        save_png(thumb,WEB/'press'/'pages'/f'{name}.png')
    for name in CASES:
        export_sheet(layout_plate(name),name,2160,'gallery')
        export_sheet(mobile_plate(name),name+'-mobile',1512,'gallery')


if __name__=='__main__':
    build()
