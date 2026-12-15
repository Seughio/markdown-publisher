"""Local reading proofs of the two trusted READMEs and their companion guides."""
from html import escape, unescape
import re
from urllib.parse import unquote

from cmarkgfm import github_flavored_markdown_to_html
from cmarkgfm.cmark import Options
from pygments import lex
from pygments.lexers.shell import PowerShellLexer
from pygments.token import Keyword, String, Name, Number, Comment

from printshop import ROOT, BRAND, WEB

DEST = BRAND / 'preview'
PAGES = {
    ROOT/'README.md': 'index.html',
    ROOT/'README.zh-CN.md': 'zh-CN.html',
    WEB/'layouts.md': 'layouts.html',
    WEB/'layouts.zh-CN.md': 'layouts.zh-CN.html',
    WEB/'README.md': 'notes.html',
    ROOT/'docs/guide.md': 'guide.html',
    ROOT/'docs/README.md': 'manual.zh-CN.html',
    ROOT/'docs/usage.md': 'usage.zh-CN.html',
    ROOT/'docs/installation.md': 'installation.html',
}
HEADING = re.compile(r'<h([1-6])>(.*?)</h\1>')


def anchor(text):
    """All current section names consist of words, spaces and simple punctuation."""
    plain = unescape(re.sub('<[^>]+>', '', text))
    return re.sub(r'[^\w -]', '', plain.lower()).replace(' ', '-')


def highlight(match):
    styles = {Keyword:'pl-k', String:'pl-s', Name.Builtin:'pl-en', Name.Variable:'pl-v',
              Number:'pl-c1', Comment:'pl-c'}
    output = []
    for kind, value in lex(unescape(match[1]), PowerShellLexer(stripnl=False, ensurenl=False)):
        css = next((v for k,v in styles.items() if kind in k), '')
        safe = escape(value)
        output.append(f'<span class="{css}">{safe}</span>' if css else safe)
    return '<pre lang="powershell"><code>'+''.join(output)+'</code></pre>'


def gfm(path):
    text = path.read_text(encoding='utf-8')
    # These project documents use picture, source and anchor tags. Do not pass
    # untrusted manuscripts to this local preview.
    html = github_flavored_markdown_to_html(text, options=Options.CMARK_OPT_UNSAFE)
    taken = set()

    def identify(m):
        stem = slug = anchor(m[2])
        index = 0
        while slug in taken:
            index += 1
            slug = f'{stem}-{index}'
        taken.add(slug)
        return f'<h{m[1]} id="{slug}">{m[2]}</h{m[1]}>'

    html = HEADING.sub(identify, html)
    return re.sub(r'<pre lang="powershell"><code>(.*?)</code></pre>', highlight, html, flags=re.S)


def render(path):
    def relative(m):
        attr, url = m.groups()
        if url.startswith(('#','https://')):
            return m[0]
        file, sep, fragment = unescape(url).partition('#')
        source = (path.parent / unquote(file)).resolve()
        name = PAGES.get(source) or '../../'+source.relative_to(ROOT).as_posix()
        return f'{attr}="{escape(name+sep+fragment)}"'

    body = re.sub(r'(srcset|src|href)="([^"]+)"', relative, gfm(path))
    zh = 'zh-CN' in PAGES[path]
    lang = 'zh-CN' if zh else 'en'
    toggle = '切换深浅色' if zh else 'Change theme'
    note = '本地预览' if zh else 'Local preview'
    name = path.relative_to(ROOT).as_posix()
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Markdown Publisher · {name}</title>
<link rel="icon" href="../identity/favicon.svg">
<link rel="stylesheet" href="proof.css">
<link rel="stylesheet" id="light" href="github-markdown-light.css" media="(prefers-color-scheme: light)">
<link rel="stylesheet" id="dark" href="github-markdown-dark.css" media="(prefers-color-scheme: dark)">
<script defer src="theme.js"></script>
</head>
<body>
<main>
<header>
  <strong>{name}</strong><span>{note}</span>
  <button type="button" title="{toggle}" aria-label="{toggle}">
    <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true">
      <circle cx="9" cy="9" r="7" fill="none" stroke="currentColor" stroke-width="1.5"/>
      <path d="M9 2a7 7 0 0 1 0 14Z" fill="currentColor"/>
    </svg>
  </button>
</header>
<article class="markdown-body">
{body}</article>
</main>
</body>
</html>
"""


def build():
    for source, output in PAGES.items():
        (DEST/output).write_text(render(source), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    build()
