"""A verbatim typesetting proof and a comparison of the two supported routes."""
import re
from editions import check_samples, crop, manuscript
from gallery import export_sheet, proof
from icons import icon
from printshop import INK, TEAL, PAPER, SOFT, RULE, ACCENT, Sheet, measure

ARTICLE = 'research-journal'
BLOCK = (10,19)
PRINTED = (.064,.290,.445,.194)
BLUE = '#285F67'


def arrow(s,x,y,end,color=TEAL,weight=2):
    d=min(10,(end-x)*.28)
    s.add(f'<path d="M{x} {y}H{end}m{-d} {-d*.7}L{end} {y}l{-d} {d*.7}" fill="none" '
          f'stroke="{color}" stroke-linecap="round" stroke-linejoin="round" stroke-width="{weight}"/>')


def code_excerpt(s,x,y,width):
    # Preserve spaces, pipes, math and empty lines directly from the audited UTF-8 input.
    start,finish=BLOCK
    lines=manuscript(ARTICLE).splitlines()[start-1:finish]
    token=r'(:{3}|[|]|\\[a-zA-Z]+|#eq-impedance|\.equation|\$+|:?-{3}:?)'
    size = min(22, (width-75)/max(measure(a,1,'code',400) for a in lines))
    for i,line in enumerate(lines):
        baseline=y+i*34
        s.type(str(i+start),x+29,baseline,16,'code',400,SOFT,align='end')
        offset=x+61
        parts=re.split(token,line)
        for word in parts:
            c=BLUE if re.fullmatch(token,word) else INK
            if word.startswith(('\\','.', '#')) or word==':::':
                c=ACCENT
            offset+=s.type(word,offset,baseline,size,'code',400,c)
        if offset>x+width:
            raise ValueError(line)
    s.line(x+44,y-18,x+44,y+313,RULE,1.25)


def before(zh=False,mobile=False):
    w,h=(814,1056) if mobile else (1600,546)
    s=Sheet(w,h,'Before and after · Small-Signal Impedance Note',PAPER,
            'Verbatim lines 10 to 19 of the research-journal sample and their printed result.')
    def head(x,y,width,original):
        label=('原稿' if original else '出版页') if zh else ('Before' if original else 'After')
        ext=('Markdown' if original else 'Research Paper / Journal')
        used=s.type(label,x,y,36 if not zh else 34,'song' if zh else 'display',400 if zh else 620,INK,-.01)
        if not original and zh:
            ext='研究论文 · 期刊论文'
            s.type(ext,x+used+26,y,25,'hei-light',400,SOFT)
        else:
            s.type(ext,x+used+26,y,29,'italic',465,SOFT,-.005,opsz=32)
        if zh:
            s.type('第 10–19 行' if original else '第 1 页',x+width,y-2,20,'hei',500,SOFT,.01,'end')
        else:
            s.type('LINES 10–19' if original else 'PAGE 01',x+width,y-2,18,'sans',570,SOFT,.12,'end')
        s.line(x,y+26,x+width,y+26)
        s.line(x,y+26,x+105,y+26,ACCENT if original else TEAL,2.6)
    head(42,67,730 if mobile else 746,True)
    code_excerpt(s,41,161,735 if mobile else 745)
    x,y=(42,590) if mobile else (853,67)
    ww=w-x-42
    head(x,y,ww,False)
    if mobile:
        s.line(42,525,w-42,525,RULE)
    else:
        s.line(817,44,817,241,RULE)
        s.line(817,297,817,506,RULE)
        arrow(s,796,269,838,ACCENT,2.4)
    detail=crop(ARTICLE,PRINTED,round(ww*1.65))
    ph=ww*detail.height/detail.width
    proof(s,detail,x,y+246-ph/2,ww,ph,'Output · Equation 1 and its parameter table')
    return s


def step(s,x,y,art,title,note,zh,large=False):
    size = 68 if large else 60
    icon(s,art,x-size/2,y-size/2,size,INK,TEAL,2.25)
    face='hei' if zh and any(ord(c)>255 for c in title) else 'sans'
    s.type(title,x,y+76,30 if large else 28,face,500 if face=='hei' else 630,INK,-.01,'middle')
    if note:
        s.type(note,x,y+117,25 if large else 23,'hei-light' if zh else 'serif',
               400 if zh else 430,SOFT,0,'middle',max_width=365)


def workflow(zh=False,mobile=False):
    w,h=(900,930) if mobile else (1536,700)
    s=Sheet(w,h,'Two paths to a checked PDF',PAPER,
            'The CLI accepts a fixed profile. The Skill interprets reader intent. Both use mdpub for the local build.')
    row=[(1,'CLI'),(2,'Agent')]
    for index,label in row:
        pos=0 if index==1 else (383 if mobile else 294)
        if mobile:
            t='命令行' if zh and index==1 else '智能体' if zh else label
            s.type(f'0{index}',43,pos+68,24,'sans',600,ACCENT)
            s.type(t,98,pos+68,38,'song' if zh else 'display',400 if zh else 650,INK)
            s.line(245 if zh or index==2 else 212,pos+58,w-41,pos+58,RULE,1.5)
        else:
            s.type(f'0{index}',50,pos+122,20,'sans',610,ACCENT,.095)
            s.type(label,49,pos+185,44,'display',630,INK,-.009)
            s.line(227,pos+66,227,pos+238,RULE)
        steps=(
            [('markdown','Markdown','指定布局' if zh else 'Choose the layout'),
             ('engine','mdpub','本地排版' if zh else 'Typeset locally'),
             ('pdf','PDF','通过检查' if zh else 'Checked output')]
            if index==1 else
            [('markdown','Markdown','加上读者与用途' if zh else '+ User intent'),
             ('skill','Agent Skill','智能选择版式' if zh else 'Select the layout'),
             ('engine','mdpub','本地排版' if zh else 'Typeset locally'),
             ('pdf','PDF','通过检查' if zh else 'Checked output')])
        if mobile:
            nodes = [131,451,768] if index==1 else [121,337,553,769]
            yy=pos+173
        else:
            nodes = [401,1007,1365] if index==1 else [401,687,1007,1365]
            yy=pos+101
        for j, (x,(art,name,note)) in enumerate(zip(nodes,steps)):
            step(s,x,yy,art,name,note,zh,mobile)
            if j<len(nodes)-1:
                arrow(s,x+(62 if mobile else 77),yy,nodes[j+1]-(62 if mobile else 77),TEAL,2.3)
    if not mobile:
        s.line(50,297,w-50,297)
        s.line(50,297,150,297,ACCENT,2.3)
    else:
        s.line(42,353,w-42,353)
    y=h-(165 if mobile else 118)
    s.rect(0,y,w,h-y,'#E8EEEC')
    s.rect(0,y,6,h-y,ACCENT)
    icon(s,'verify',43,y+(55 if mobile else 31),55,INK,ACCENT)
    if zh:
        s.type('语义增强须单独授权',128,y+(64 if mobile else 70),30,'hei',500,INK)
        s.type('在副本中添加标记，核对差异，验证后交付 PDF。',128 if mobile else 529,y+(119 if mobile else 70),26,'hei-light',400,INK)
    else:
        s.type('With explicit approval',127,y+(64 if mobile else 70),32,'italic',520,INK,opsz=32)
        s.type('Mark up a copy, review the diff and verify the PDF.' if mobile
               else 'The Skill marks up a copy, shows the diff and verifies the result.',
               128 if mobile else 531,y+(119 if mobile else 69),28,'serif',422,INK,max_width=745 if mobile else 940)
    return s


def build():
    check_samples()
    for zh in (False,True):
        for mobile in (False,True):
            suffix=('-mobile' if mobile else '')+('-zh' if zh else '')
            for name, art in [('before-after',before(zh,mobile)),('workflow',workflow(zh,mobile))]:
                export_sheet(art,name+suffix,art.w*2)


if __name__=='__main__':
    build()
