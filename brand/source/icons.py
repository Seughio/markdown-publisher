"""Original editorial line drawings for the masthead and workflow."""
from printshop import BRAND, INK, PAPER, TEAL, SLATE, Sheet, WEB, measure, save_png, raster

# One continuous ink stroke and an optional mark in the second plate.
ART = {
    'profiles': (
        'M3 15L24 4L45 15L24 26Z M4 24L24 35L44 24 M4 33L24 44L44 33',
        'M8 21.8L4 24M40 21.8L44 24'),
    'layouts': (
        'M5 5H21V24H5ZM27 5H43V16H27ZM5 30H21V43H5Z',
        'M27 22H43V43H27ZM32 28H38M32 33H38'),
    'type': (
        'M4 41H16M9 40L23 5H26L40 41M31 41H45M16 27H33M23 6L36 41',
        'M4 32V8M1 11L4 8L7 11M1 29L4 32L7 29M34 5H44'),
    'repeat': (
        'M43 20A19.5 19.5 0 0 0 7 14L4 19M3 10L4 19L13 17M5 28A19.5 19.5 0 0 0 41 34L44 29M35 31L44 29L45 38',
        'M15.5 24L21.5 30L33.5 17'),
    'book': (
        'M3 7Q18 4 24 12Q30 4 45 7V38Q32 35 24 42Q16 35 3 38ZM24 12V42',
        'M9 15Q14 14 19 17M9 21Q14 20 19 23'),
    'markdown': (
        'M9 3H29L40 14V45H9ZM29 3V14H40M15 34V22L20 29L25 22V34',
        'M32 22V34M28.5 30L32 34L35.5 30'),
    'engine': (
        'M3 13L24 3L45 13L24 24ZM4 24L24 34L44 24M4 34L24 44L44 34',
        'M18 13H30M24 10V16'),
    'intent': (
        'M5 5H43V31H24L13 41V31H5ZM12 13H35M12 21H22',
        'M35 21Q35 31 25 32Q35 33 35 43Q36 33 45 32Q36 31 35 21Z'),
    'skill': (
        'M7 42L11 18L30 8L41 19L31 38ZM7 42L21 28M20 25A4 4 0 1 0 28 25A4 4 0 1 0 20 25M33 5L44 16',
        'M11 2Q11 10 3 10Q11 11 11 19Q12 11 19 10Q12 10 11 2Z'),
    'pdf': (
        'M9 3H29L40 14V45H9ZM29 3V14H40M16 22H32M16 28H32M16 34H25',
        'M9 3H23M9 45H25'),
    'terminal': (
        'M3 7H45V41H3ZM3 16H45M9 11.5H10M15 11.5H16M12 23L18 28L12 33',
        'M23 33H33'),
    'verify': (
        'M7 6H30L41 17V21M7 6V43H23M30 6V17H41M13 18H23M13 24H23M13 30H18',
        'M22 35A11 11 0 1 1 44 35A11 11 0 1 1 22 35M28 35L32 39L38 31'),
}


def icon(page, key, x, y, size, ink=INK, spot=TEAL, stroke=2.25):
    base, detail = ART[key]
    page.add(f'<g transform="translate({x} {y}) scale({size/48})" fill="none" '
             f'stroke-width="{stroke}" stroke-linejoin="round" stroke-linecap="round">'
             f'<path stroke="{ink}" d="{base}"/><path stroke="{spot}" d="{detail}"/></g>')


def navigation(kind, zh=False, mobile=False):
    captions = {
        'start': ('terminal','Get started','Start','快速开始','开始'),
        'layouts':('layouts','Explore layouts','Layouts','浏览版式','版式'),
        'guide': ('book','Documentation','Guide','使用指南','指南')
    }
    art, en, short, cn, cn_short = captions[kind]
    caption = (cn_short if mobile else cn) if zh else (short if mobile else en)
    width,height = (87,36) if mobile else (188,46)
    s=Sheet(width,height,caption)
    primary = kind=='start'
    color, ground=(PAPER,INK) if primary else (INK,PAPER)
    s.rect(.6,.6,width-1.2,height-1.2,ground,f'rx="5" stroke="{SLATE}" stroke-width="1"')
    face,weight=('hei',500) if zh else ('sans',590)
    size = (14 if mobile else 16.5) if zh else (12.5 if mobile else 15.7)
    text_width=measure(caption,size,face,weight,0,15)
    gap,icon_size = (5,16) if mobile else (10,21)
    dx=(width-text_width-icon_size-gap)*.5
    icon(s,art,dx,(height-icon_size)/2,icon_size,color,PAPER if primary else TEAL,2.65)
    s.type(caption,dx+gap+icon_size,height/2+size*.355,size,face,weight,color,opsz=15)
    return s


def build():
    for name in ART:
        s = Sheet(48, 48, 'Markdown Publisher · '+('PDF' if name == 'pdf' else name.title()))
        icon(s, name, 0, 0, 48)
        s.export('identity/icons/'+name, 288, aa=2)
    target = WEB/'nav'
    target.mkdir(exist_ok=True, parents=True)
    for key in ('start','layouts','guide'):
        for narrow in (False, True):
            for zh in (False, True):
                art = navigation(key,zh,narrow)
                name = key+('-mobile' if narrow else '')+('-zh' if zh else '')
                (target/(name+'.svg')).write_text(art.svg(),encoding='utf-8',newline='\n')
                save_png(raster(art.svg(),art.w*4), BRAND/'identity/nav'/(name+'.png'))


if __name__ == '__main__':
    build()
