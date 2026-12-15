"""Read-only access to the audited public examples and original illustrated notes."""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess

from PIL import Image
from printshop import ROOT, CACHE, WEB

SAMPLES = ROOT/'samples'
PRESS = WEB/'press'
NOTES = {c['name']: c for c in json.loads((PRESS/'proofs.json').read_text(encoding='utf-8'))['cases']}
CASES = {c['name']: c for c in json.loads((SAMPLES/'samples.json').read_text(encoding='utf-8'))['cases']}
PROFILES = {
    'academic-notes': 'Academic Notes', 'technical-report': 'Technical Report',
    'editorial-essay': 'Editorial Essay', 'consulting-report': 'Consulting Report',
    'developer-docs': 'Developer Docs', 'research-paper': 'Research Paper',
}


def check_samples():
    profiles = runpy.run_path(str(ROOT/'src/mdpub/registry.py'))['PROFILES']
    registered = {(p.id, layout) for p in profiles.values() for layout in p.layouts}
    used = {(c['profile'], c['layout']) for c in CASES.values()}
    if len(NOTES) != 10 or {(c['profile'], c['layout']) for c in NOTES.values()} != registered:
        raise ValueError('Each layout requires one original design note.')
    if len(CASES) != 10 or used != registered or set(PROFILES) != set(profiles):
        raise ValueError('Review the gallery against the profile registry before publishing.')
    for name, c in NOTES.items():
        for key in (('source','figure','pdf') if 'figure' in c else ('source','pdf')):
            if sha256((PRESS/c[key]).read_bytes()).hexdigest() != c[key+'_sha256']:
                raise ValueError(f'Changed {key} for {name}. Verify the printed note first.')
    attribution = (SAMPLES/'ATTRIBUTION.md').read_text(encoding='utf-8')
    for name, c in CASES.items():
        if f'| {chr(96)}{name}{chr(96)} |' not in attribution:
            raise ValueError(f'No attribution row for {name}')
        for kind in ('source', 'pdf', 'preview'):
            if sha256((SAMPLES/c[kind]).read_bytes()).hexdigest() != c[kind+'_sha256']:
                raise ValueError(f'Unverified {kind} for {name}')
        fixture = ROOT/'skill/markdown-publisher/references/examples/fixtures'/Path(c['source']).name
        if sha256(fixture.read_bytes()).hexdigest() != c['source_sha256']:
            raise ValueError(f'Example and published source differ for {name}')


def manuscript(name):
    return (SAMPLES/CASES[name]['source']).read_text(encoding='utf-8')


_rendered = set()


@lru_cache(10)
def page(name):
    base, c = (PRESS, NOTES[name]) if name in NOTES else (SAMPLES, CASES[name])
    source = base/c['pdf']
    if sha256(source.read_bytes()).hexdigest() != c['pdf_sha256']:
        raise ValueError(f'Unverified PDF for {name}')
    CACHE.mkdir(parents=True, exist_ok=True)
    stem = CACHE/('page-'+c['pdf_sha256']+'-216')
    png = stem.with_suffix('.png')
    # Recreate each raster once per invocation, even with a populated cache.
    if png not in _rendered or not png.exists():
        subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-r', '216', '-png',
                        '-singlefile', str(source), str(stem)], check=True)
        _rendered.add(png)
    return Image.open(png).convert('RGB')


def crop(name, region, width):
    """Crop in page-width units. Never stretch or reconstruct a typeset element."""
    im = page(name)
    x,y,w,h = region
    if x<0 or y<0 or x+w>1.00001 or (y+h)*im.width>im.height:
        raise ValueError((name, region))
    return im.resize((width, round(width*h/w)), Image.Resampling.LANCZOS,
                     box=tuple(v*im.width for v in (x, y, x+w, y+h)))
