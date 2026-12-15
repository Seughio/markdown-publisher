"""Build the identity and README images from local, verified sources."""
import argparse
from hashlib import sha256
from html import unescape
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import unquote

sys.dont_write_bytecode = True

from PIL import Image

from editions import CASES, NOTES, PRESS, check_samples
import preview
from printshop import ROOT, BRAND, WEB, CACHE, prepare_cjk

SUMS = BRAND/'SHA256SUMS'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def inventory():
    files = [ROOT/f for f in ('.gitattributes', 'README.md', 'README.zh-CN.md', 'BRAND.md', 'docs/guide.md')]
    for folder in (BRAND, WEB):
        files += [p for p in folder.rglob('*') if p.is_file() and p != SUMS and '__pycache__' not in p.parts]
    return {p.relative_to(ROOT).as_posix():digest(p) for p in sorted(files, key=lambda p:p.as_posix())}


def check_links(record=False):
    articles = {p:preview.gfm(p) for p in preview.PAGES}
    for path in (ROOT/'BRAND.md', BRAND/'README.md', BRAND/'SOURCES.md'):
        articles[path] = preview.gfm(path)
    for doc, html in articles.items():
        for url in re.findall(r'(?:href|src|srcset)="([^"]+)"', html):
            if url.startswith('https://'):
                continue
            file, _, tag = unquote(unescape(url)).partition('#')
            dest = (doc.parent/file).resolve() if file else doc
            if record and dest == SUMS:
                continue  # The first record creates this file.
            if not dest.is_relative_to(ROOT) or not dest.exists():
                raise ValueError(f'Broken link in {doc.name}: {url}')
            if tag and dest in articles and f'id="{tag}"' not in articles[dest]:
                raise ValueError(f'Broken anchor in {doc.name}: {url}')
    for src, target in preview.PAGES.items():
        if preview.render(src) != (preview.DEST/target).read_text(encoding='utf-8'):
            raise ValueError(f'Run preview.py to refresh {target}.')


def verify(record=False):
    check_samples()
    check_links(record)
    for p, size in [(WEB/'social-preview.png',(1280,640)), (WEB/'hero.png',(3072,1328)),
                    (WEB/'hero-mobile.png',(1536,1640)), (WEB/'board.png',(4800,3304)),
                    (WEB/'applications.png',(4800,3304))]:
        with Image.open(p) as im:
            if im.size != size:
                raise ValueError(f'Unexpected size for {p.name}: {im.size}')
    for lang in ('', '.zh-CN'):
        body = (WEB/f'layouts{lang}.md').read_text(encoding='utf-8')
        for name, case in CASES.items():
            command = f"--profile {case['profile']} --layout {case['layout']}"
            if command not in body or f'gallery/{name}.png' not in body:
                raise ValueError(f'Missing layout {name} in layouts{lang}.md')
    actual = inventory()
    if record:
        SUMS.write_text(''.join(f'{h}  {p}\n' for p,h in actual.items()), encoding='utf-8', newline='\n')
        print(f'Recorded {len(actual)} files.')
    else:
        expected = {p:h for h,p in (line.split('  ',1) for line in SUMS.read_text(encoding='utf-8').splitlines())}
        changed = [p for p in sorted(expected.keys() | actual.keys()) if actual.get(p) != expected.get(p)]
        if changed:
            raise ValueError('Review changes against brand/SHA256SUMS:\n'+'\n'.join(changed))
        print(f'Checked {len(actual)} files, 20 source/PDF pairs, the registry and local links.')


def typeset(program):
    """Use an existing mdpub installation. Never replace a published page."""
    output = CACHE/'printed'
    output.mkdir(exist_ok=True, parents=True)
    env = dict(os.environ, TYPST_FONT_PATHS=str(CACHE/'fonts'), TYPST_IGNORE_SYSTEM_FONTS='true')
    changed = []
    for note in NOTES.values():
        pdf = output/note['pdf']
        command = [program,'convert',str(PRESS/note['source']),'--profile',note['profile'],
                   '--layout',note['layout'],'-o',str(pdf),'--format','json']
        run = subprocess.run(command, env=env, capture_output=True, encoding='utf-8')
        if run.returncode:
            raise RuntimeError(run.stderr + run.stdout)
        data = json.loads(run.stdout)
        if (digest(pdf) != note['pdf_sha256'] or data['pages'] != 1 or data['warnings']
                or data['layout'] != note['layout'] or data['profile'] != note['profile']):
            changed.append(note['name'])
    if changed:
        raise ValueError(f'Review {changed} in {output}. Check tool and font versions.')
    print('All ten new PDFs match the printed notes byte for byte.')


def draw():
    import engraving
    import proofs
    import studies
    engraving.build()
    with TemporaryDirectory() as directory:
        stage = Path(directory)
        proofs.build(stage)
        studies.build(stage)
        for figure in stage.glob('*.png'):
            if digest(figure) != digest(PRESS/figure.name):
                raise ValueError(f'Review the changed {figure.name} against its article before updating it.')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    action = ap.add_mutually_exclusive_group()
    action.add_argument('--check',action='store_true',help='Verify files and references without rebuilding.')
    action.add_argument('--record',action='store_true',help='Record reviewed files without rebuilding.')
    action.add_argument('--typeset',metavar='MDPUB',help='Reproduce the ten notes in a separate directory and compare.')
    ap.add_argument('--fetch-fonts',action='store_true',help='Fetch missing pinned Noto fonts with curl.')
    ap.add_argument('--redraw',action='store_true',help='Also draw the engraving and verify the article illustrations.')
    args = ap.parse_args()
    if args.check or args.record:
        if args.redraw or args.fetch_fonts:
            ap.error('Use --check or --record on its own.')
        verify(args.record)
        return
    if args.typeset and args.redraw:
        ap.error('Use --redraw with the graphics build.')
    check_samples()
    prepare_cjk(args.fetch_fonts, typeset=bool(args.typeset))
    if args.typeset:
        typeset(args.typeset)
        return
    import board, covers, explain, gallery, icons, identity, volume
    if args.redraw or not (BRAND/'illustration/reading-room.png').exists():
        print('Drawing the library and article illustrations.', flush=True)
        draw()
    for step in (identity, icons, covers, gallery, explain, board, volume, preview):
        print(f'Building {step.__name__}', flush=True)
        step.build()
    print('Ready for review. Use --check to compare against the recorded files.')


if __name__ == '__main__':
    main()
