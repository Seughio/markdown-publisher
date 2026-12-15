"""The open book is drafted on a 512 by 332 grid. Coordinates are optical."""
from printshop import BRAND, INK, TEAL, SLATE, PAPER, Sheet, raster, save_png

# Mirror only the leaves. The hand-lettered M has a heavy left diagonal
# and a thin return. Its vertex sits left of the fold for optical balance.
INITIAL = ('M166 53H210L260 162L304 53H346V59L340 60Q330 61 330 73V174'
           'Q330 186 342 187L346 187V193H287V187L293 186Q304 185 304 174'
           'V79L254 194H248L193 76V168Q193 185 205 186L213 187V193H165V187'
           'L170 186Q183 185 183 168V77Q183 62 171 60L166 59Z')
# The gaps between leaves are open, including in the one-ink version.
COVER = ('M12 84Q19 81 28 80L19 293C91 293 182 285 236 300Q247 303 256 306'
         'Q265 303 276 300C330 285 421 293 493 293L484 80Q493 81 500 84'
         'L511 310L297 310C286 310 287 325 265 325H247C225 325 226 310 215 310'
         'H1Z')
LEAVES = [
    'M39 52L56 49L49 263C121 260 206 263 256 307V314C198 270 108 281 30 282Z',
    'M67 31Q78 29 95 30V217C150 221 222 240 256 299V312C204 254 117 251 60 253Z',
    'M95 8C155 4 228 10 256 56V70C232 20 157 10 102 14L101 214'
    'C169 219 233 248 256 294V306C221 251 164 228 94 221Z'
]
BINDING = 'M256 54Q260 61 256 112Q252 61 256 54ZM256 207Q260 247 256 279Q252 247 256 207Z'


def mark(sheet, x, y, width, mono=None, variant='full'):
    scale = width/512
    colors = [mono]*4 if mono else ['#365A63', '#436C71', TEAL, '#426B72']
    sheet.add(f'<g transform="translate({x} {y}) scale({scale})" aria-label="Markdown Publisher">')
    if variant == 'full':
        sheet.add(f'<path fill="{colors[0]}" d="{COVER}"/>')
        for i, d in enumerate(LEAVES):
            for flip in [False, True]:
                t = 'translate(512 0) scale(-1 1)' if flip else 'translate(0 0)'
                sheet.add(f'<g transform="{t}">')
                sheet.add(f'<path fill="{colors[i+1]}" d="{d}"/>')
                sheet.add('</g>')
        sheet.add(f'<path d="M255 293L256 294L257 293V305H255Z" fill="{colors[-1]}"/>')
        sheet.add(f'<path d="{BINDING}" fill="{mono or SLATE}"/>')
        sheet.add(f'<path d="{INITIAL}" fill="{mono or INK}"/>')
    elif variant == 'avatar':
        for flip in [False, True]:
            t = 'translate(512 0) scale(-1 1)' if flip else 'translate(0 0)'
            sheet.add(f'<g transform="{t}" fill="{mono or PAPER}">')
            for d in [
                'M16 83L32 78L24 291C117 283 207 290 256 307V325C192 302 93 308 3 312Z',
                'M54 49L71 45L66 243C150 246 214 264 256 302V319C196 264 95 266 46 264Z',
                'M95 17Q103 16 112 16V196Q210 209 256 298V315Q209 222 94 215Z']:
                sheet.add(f'<path d="{d}"/>')
            sheet.add('</g>')
        sheet.add(f'<path transform="translate(-51.2 -46) scale(1.2)" d="{INITIAL}" fill="{mono or PAPER}"/>')
    elif variant == 'micro':
        sheet.add(f'<path d="M13 33H46V221Q179 209 256 280Q333 209 466 221V33H499L509 266'
                  f'Q365 242 266 323H246Q147 242 3 266Z" fill="{mono or TEAL}"/>')
        sheet.add(f'<path d="M83 1H170L261 149L337 1H427V28H398V178H426V205H310V178H340V63'
                  f'L266 212H236L163 84V178H185V205H88V178H116V28H83Z" fill="{mono or INK}"/>')
    else:
        raise ValueError(variant)
    sheet.add('</g>')


def lockup(s, x, y, width, mono=None):
    s.add(f'<g transform="translate({x} {y}) scale({width/1340})">')
    mark(s, 4, 21, 508, mono)
    s.type('Markdown', 583, 123, 148, 'display', 670, mono or INK, -.009)
    s.type('Publisher', 583, 278, 157, 'display', 670, mono or INK, -.006)
    s.type('OPEN SOURCE PUBLISHING', 590, 364, 39, 'sans', 630, mono or INK, .212, opsz=14)
    s.add('</g>')


def compact_lockup(s,x,y,width):
    s.add(f'<g transform="translate({x} {y}) scale({width/198})">')
    mark(s,0,6,57,None,'micro')
    s.type('Markdown',74,22,24,'display',660,INK,-.012)
    s.type('Publisher',74,48,25.5,'display',660,INK,-.01)
    s.add('</g>')


def signature():
    strip = Sheet(1152, 148, 'Markdown Publisher · Horizontal signature')
    mark(strip, 3, 10, 195)
    strip.line(235, 14, 235, 134, SLATE, 2)
    strip.type('Markdown Publisher', 271, 106, 92, 'display', 670, INK, -.008)
    return strip


def build():
    for suffix, color in [('', None), ('-mono', INK), ('-reverse', PAPER)]:
        plate = Sheet(1340, 384, 'Markdown Publisher · Open Source Publishing')
        lockup(plate, 0, 0, 1340, color)
        plate.export('identity/lockup'+suffix, 2680, aa=2)
        plate = Sheet(512, 332, 'Markdown Publisher · Book mark')
        mark(plate, 0, 0, 512, color)
        plate.export('identity/mark'+suffix, 1536, aa=2)

    short = Sheet(198,56,'Markdown Publisher · Compact signature')
    compact_lockup(short,0,0,198)
    short.export('identity/compact',1188,aa=2)
    strip = signature()
    strip.export('identity/signature', 2304, aa=2)
    avatar = Sheet(640, 640, 'Markdown Publisher · Avatar', INK)
    mark(avatar, 80, 168, 480, PAPER, 'avatar')
    avatar.export('identity/avatar', 1280, aa=2)
    compact = Sheet(512, 352, 'Markdown Publisher · Small-size mark')
    mark(compact, 0, 14, 512, None, 'micro')
    compact.export('identity/small', 1024, aa=2)
    fav = Sheet(512, 512, 'Markdown Publisher · Site icon')
    fav.rect(0, 0, 512, 512, INK, 'rx="88"')
    mark(fav, 32, 118, 448, PAPER, 'micro')
    fav.export('identity/favicon', 512, aa=2)
    for edge in [16, 24, 32, 48]:
        save_png(raster(fav.svg(), edge, aa=10), BRAND/'identity'/f'favicon-{edge}.png')


if __name__ == '__main__':
    build()
