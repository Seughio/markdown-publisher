"""Shared drawing helpers. Outlined type keeps the plates portable in image viewers."""
from base64 import b64encode
from functools import lru_cache
from html import escape
from io import BytesIO
from hashlib import sha256
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from PIL import Image
import resvg_py
import uharfbuzz as hb

SOURCE = Path(__file__).resolve().parent
BRAND = SOURCE.parent
ROOT = BRAND.parent
WEB = ROOT / 'docs/brand'
CACHE = ROOT / 'verification-output/brand-cache'
INK, TEAL, SLATE, ACCENT, PAPER = '#243D48', '#527F80', '#7A9199', '#A85540', '#F8F7F4'
RULE, SOFT = '#BFCBCB', '#49636B'
FONTS = {k: SOURCE/'fonts'/f'{v}.ttf' for k, v in {
    'display': 'PlayfairDisplay', 'serif': 'SourceSerif4', 'italic': 'SourceSerif4-Italic', 'sans': 'Inter'
}.items()}
FONTS.update({key: CACHE/'fonts'/f'Noto{name}.otf' for key, name in
              [('song','SerifSC-Regular'),('hei','SansSC-Medium'),('hei-light','SansSC-Regular')]})
FONTS['code'] = ROOT/'src/mdpub/assets/M4/developer-docs/assets/fonts/JetBrainsMono-Regular.ttf'


# Same unmodified static files and pinned source as the publishing CI.
CJK_HASHES = {
    'song':'e8f396decc1f0963a016a989c3d8852e863d1350996f573860a80767c83a1cd3',
    'hei':'7633f5a016d4dd95e685a69633d818aabc4644c4b08e26bd35b1b30c45ed5dda',
    'hei-light':'faa6c9df652116dde789d351359f3d7e5d2285a2b2a1f04a2d7244df706d5ea9',
    'NotoSansSC-Bold.otf':'c6cb5a93abaa9edc8ee7463b7ebb7f42d618d40e6ed2f7a5371c97b0b64767c0',
    'NotoSerifSC-Medium.otf':'e4e9beb5aaeb951e101aa8f122e2a6801ea9e48ac9f9b6bdfeef2436b55bc8ee',
    'NotoSerifSC-Bold.otf':'24693d48bdb9152f0a06b02af625638a1097abd6de4010ebba027f6e82710527',
}


def prepare_cjk(download=False, typeset=False):
    import subprocess
    base = 'https://raw.githubusercontent.com/notofonts/noto-cjk/f8d157532fbfaeda587e826d4cd5b21a49186f7c'
    for key, digest in CJK_HASHES.items():
        if key not in FONTS and not typeset:
            continue
        path = FONTS.get(key, CACHE/'fonts'/key)
        if not path.exists() and download:
            path.parent.mkdir(parents=True, exist_ok=True)
            folder = 'Serif' if 'Serif' in path.name else 'Sans'
            from tempfile import TemporaryDirectory
            with TemporaryDirectory(dir=path.parent) as tmp:
                copy = Path(tmp)/path.name
                subprocess.run(['curl','-fLsS','--retry','3','-o',str(copy),
                                f'{base}/{folder}/SubsetOTF/SC/{path.name}'], check=True)
                if sha256(copy.read_bytes()).hexdigest() != digest:
                    raise ValueError(f'Unexpected font digest for {path.name}.')
                copy.replace(path)
        if not path.exists():
            raise FileNotFoundError(f'{path.name} is missing. Use --fetch-fonts or provide it in {path.parent}.')
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Check {path.name} against the pinned upstream file.')


def number(x):
    return f'{x:.2f}'.rstrip('0').rstrip('.') if x else '0'


@lru_cache(None)
def face(family, weight, optical):
    path = FONTS[family]
    if family in CJK_HASHES and (not path.is_file() or sha256(path.read_bytes()).hexdigest() != CJK_HASHES[family]):
        raise ValueError('Use build.py --fetch-fonts to obtain the verified CJK faces.')
    font = TTFont(path)
    variations = {a.axisTag: (weight if a.axisTag == 'wght' else optical)
                  for a in font['fvar'].axes} if 'fvar' in font else {}
    hfont = hb.Font(hb.Face(path.read_bytes()))
    hfont.set_variations(variations)
    return hfont, font.getGlyphSet(location=variations), font.getGlyphOrder(), font['head'].unitsPerEm


@lru_cache(None)
def glyph_path(family, weight, opsz, idx):
    _, glyphs, order, _ = face(family, weight, opsz)
    pen = SVGPathPen(glyphs, ntos=number)
    glyphs[order[idx]].draw(pen)
    return pen.getCommands()


@lru_cache(1200)
def shape(text, family, weight, opsz, tracking):
    font, _, _, upm = face(family, weight, opsz)
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, {'kern': True, 'liga': tracking < .03 and family != 'code',
                       'calt': family != 'code'})
    x, points = 0, []
    for info, pos in zip(b.glyph_infos, b.glyph_positions):
        if info.codepoint == 0:
            raise ValueError(f'Glyph missing in {family} for {text!r}')
        points.append((info.codepoint, x + pos.x_offset, pos.y_offset))
        x += pos.x_advance + tracking * upm
    return (x - tracking * upm) / upm, upm, points


def measure(text, size=16, family='sans', weight=450, tracking=0, opsz=20):
    return shape(text, family, weight, opsz, tracking)[0] * size if text else 0


def raster(svg, width, aa=1):
    raw = resvg_py.svg_to_bytes(svg_string=svg, width=round(width*aa), skip_system_fonts=True)
    image = Image.open(BytesIO(raw)).convert('RGBA')
    if aa != 1:
        image = image.resize((width, round(image.height/aa)), Image.Resampling.LANCZOS)
    return image


def save_png(im, path):
    if im.mode == 'RGBA' and im.getextrema()[3][0] == 255:
        im = im.convert('RGB')
    path.parent.mkdir(exist_ok=True, parents=True)
    im.save(path, compress_level=9)


def bitmap_uri(image):
    if isinstance(image, Path):
        return 'data:image/png;base64,' + b64encode(image.read_bytes()).decode()
    buf = BytesIO()
    image.save(buf, 'PNG', compress_level=6)
    return 'data:image/png;base64,' + b64encode(buf.getvalue()).decode()


class Sheet:
    def __init__(self, w, h, title, paper=None, description=''):
        self.w, self.h, self.title, self.description = w, h, title, description
        self.defs, self.body = {}, []
        if paper:
            self.rect(0, 0, w, h, paper)

    def add(self, data):
        self.body.append(data)

    def line(self, x, y, u, v, color=RULE, width=1):
        self.add(f'<path d="M{x} {y}L{u} {v}" stroke="{color}" stroke-width="{width}" fill="none"/>')

    def rect(self, x, y, w, h, color, extras=''):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {extras}/>')

    def image(self, im, x, y, w, h, name=''):
        self.add(f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" '
                 f'xlink:href="{bitmap_uri(im)}"><title>{escape(name)}</title></image>')

    def type(self, text, x, y, size=16, family='sans', weight=450, color=INK,
             tracking=0, align='start', opsz=20, max_width=None):
        if not text:
            return 0
        width, upm, points = shape(text, family, weight, opsz, tracking)
        if max_width and width * size > max_width:
            raise ValueError(f'{text!r} is {size*width:.1f} wide, expected <= {max_width}')
        scale = size / upm
        dx = x - {'start': 0, 'middle': .5, 'end': 1}[align] * size * width
        uses = []
        for idx, gx, gy in points:
            key = f't-{family}-{weight}-{opsz}-{idx}'
            d = glyph_path(family, weight, opsz, idx)
            if d:
                self.defs[key] = f'<path id="{key}" d="{d}"/>'
                uses.append(f'<use xlink:href="#{key}" x="{number(gx)}" y="{number(gy)}"/>')
        self.add(f'<g aria-label="{escape(text, quote=True)}" fill="{color}" '
                 f'transform="translate({number(dx)} {number(y)}) scale({scale} {-scale})">'
                 + ''.join(uses) + '</g>')
        return width * size

    def wrap(self, text, x, y, width, leading, size=16, family='serif', weight=420,
             color=INK, tracking=0, opsz=20):
        line = ''
        for word in text.split():
            trial = f'{line} {word}' if line else word
            if measure(trial, size, family, weight, tracking, opsz) <= width:
                line = trial
            else:
                self.type(line, x, y, size, family, weight, color, tracking, opsz=opsz, max_width=width)
                line, y = word, y+leading
        self.type(line, x, y, size, family, weight, color, tracking, opsz=opsz, max_width=width)
        return y

    def svg(self):
        return '\n'.join([
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img">',
            '<title>'+escape(self.title)+'</title>', '<desc>'+escape(self.description)+'</desc>',
            '<defs>', *self.defs.values(), '</defs>', *self.body, '</svg>\n'])

    def export(self, stem, width, aa=1, png=None):
        path = BRAND/stem
        path.parent.mkdir(exist_ok=True, parents=True)
        svg = self.svg()
        path.with_suffix('.svg').write_text(svg, encoding='utf-8', newline='\n')
        img = raster(svg, width, aa)
        save_png(img, png or path.with_suffix('.png'))
        return img
