"""A chapter's Markdown to HTML: TypeScript and shell code highlighted with the reels' colours, headings given ids."""
from __future__ import annotations

import html
import re

import markdown

TOKEN = re.compile(r"(?P<c>//[^\n]*)|(?P<s>`(?:\\.|[^`\\])*`|'(?:\\.|[^'\\\n])*'|\"(?:\\.|[^\"\\\n])*\")"
                   r"|(?P<n>\b\d+(?:\.\d+)?\b)"
                   r"|(?P<k>\b(?:import|from|export|const|let|var|await|async|return|if|else|for|of|new|class|"
                   r"extends|type|interface|true|false|null|undefined)\b)"
                   r"|(?P<f>\b[A-Za-z_$][\w$]*(?=\s*\())|(?P<p>[{}()\[\];,.=>])")
H2 = re.compile(r'<h2 id="([^"]+)">(.*?)</h2>')
CODE = re.compile(r'<pre><code(?: class="language-(\w+)")?>(.*?)</code></pre>', re.S)


def highlight(code: str) -> str:
    """Code to spans: .tc comment, .ts string, .tn number, .tk keyword, .tf function, .tp punctuation."""
    out, pos = [], 0
    for m in TOKEN.finditer(code):
        out.append(html.escape(code[pos:m.start()]))
        out.append(f'<span class="t{m.lastgroup}">{html.escape(m.group())}</span>')
        pos = m.end()
    out.append(html.escape(code[pos:]))
    return "".join(out)


def chapter_html(md_text: str) -> str:
    """The chapter without its title (the page sets it), with highlighted code and heading ids."""
    body = re.sub(r"\A# .*\n+", "", md_text)
    rendered = markdown.markdown(body, extensions=["fenced_code", "tables", "toc"])
    return CODE.sub(lambda m: f"<pre><code>{highlight(html.unescape(m.group(2)))}</code></pre>", rendered)


def contents(chapter: str) -> list[tuple[str, str]]:
    """(id, title) of each section, for "On this page"."""
    return H2.findall(chapter)


def read_minutes(md_text: str, words_per_minute: int) -> int:
    prose = re.sub(r"```.*?```", "", md_text, flags=re.S)
    return max(1, round(len(prose.split()) / words_per_minute))
