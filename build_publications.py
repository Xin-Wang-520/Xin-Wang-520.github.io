"""Regenerate both publication pages with `python3 build_publications.py`."""

from html import escape
from itertools import groupby
from pathlib import Path
import re
from urllib.parse import quote


ROOT = Path(__file__).resolve().parent
ENTRY = re.compile(r"^\s*@\w+\s*\{\s*([^,]+),", re.MULTILINE)
FIELD = re.compile(r"\s*([\w-]+)\s*=\s*")


def read_value(source, start):
    """Read a braced, quoted or bare field value, retaining inner title casing."""
    opening = source[start]
    if opening not in '{"':
        match = re.match(r"[^,}\s]+", source[start:])
        if not match:
            raise ValueError(f"Missing BibTeX field value at position {start}")
        return match[0], start + match.end()

    depth = 0
    pos = start + 1
    while pos < len(source):
        char = source[pos]
        if char == "\\":
            pos += 2
            continue
        if depth == 0 and char == ('}' if opening == '{' else '"'):
            return source[start + 1 : pos], pos + 1
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
        pos += 1
    raise ValueError(f"Unterminated BibTeX field at position {start}")


def read_papers(source):
    papers = []
    for entry in ENTRY.finditer(source):
        fields = {}
        pos = entry.end()
        while (field := FIELD.match(source, pos)):
            value, pos = read_value(source, field.end())
            value = " ".join(value.split()).replace("{", "").replace("}", "")
            fields[field[1].lower()] = re.sub(r"\\([&#%_$])", r"\1", value)
            while pos < len(source) and source[pos].isspace():
                pos += 1
            if source[pos : pos + 1] != ",":
                break
            pos += 1
        if not source[pos:].lstrip().startswith("}"):
            raise ValueError(f"Unexpected field syntax in {entry[1]}")
        missing = {"title", "author", "year", "journal", "doi"} - fields.keys()
        if missing:
            raise ValueError(f"Missing {', '.join(sorted(missing))} in {entry[1]}")
        papers.append(fields)
    if not papers:
        raise ValueError("The bibliography contains no papers")
    return sorted(papers, key=lambda paper: int(paper["year"]), reverse=True)


def render_authors(authors):
    names = []
    for author in re.split(r"\s+and\s+", authors):
        surname, comma, given = author.partition(",")
        name = f"{given.strip()} {surname.strip()}" if comma else author.strip()
        names.append("<strong>Xin Wang</strong>" if name == "Xin Wang" else escape(name))
    return ", ".join(names)


def render_paper(paper):
    volume = paper.get("volume", "")
    if issue := paper.get("number"):
        volume += f"({issue})"
    pages = paper.get("pages", "").replace("--", "–")
    details = ", ".join(filter(None, (volume, pages)))
    citation = f"<cite>{escape(paper['journal'])}</cite>"
    if details:
        citation += f", {escape(details)}"
    doi_url = "https://doi.org/" + quote(paper["doi"], safe="/:().-")
    return f"""        <li class="paper-item" lang="en">
          <h3><a href="{escape(doi_url)}">{escape(paper['title'])}</a></h3>
          <p class="authors">{render_authors(paper['author'])}</p>
          <p class="journal">{citation}</p>
        </li>"""


def render_years(papers):
    sections = []
    for year, grouped in groupby(papers, key=lambda paper: paper["year"]):
        items = "\n".join(render_paper(paper) for paper in grouped)
        sections.append(f"""    <section class="year-group" data-year="{year}" aria-labelledby="year-{year}">
      <h2 id="year-{year}">{year}</h2>
      <ol class="paper-list">
{items}
      </ol>
    </section>""")
    return "\n".join(sections)


def render_page(papers, chinese):
    lang = "zh-CN" if chinese else "en"
    other_lang = "en" if chinese else "zh-CN"
    def label(en, zh):
        return zh if chinese else en
    suffix = "-zh" if chinese else ""
    home = f"index{suffix}.html"
    publications = f"publications{suffix}.html"
    alternate = label("publications-zh.html", "publications.html")
    title = label("Publications", "论文目录")
    start, end = papers[-1]["year"], papers[0]["year"]
    timespan = start if start == end else f"{start}–{end}"
    summary = label(f"{len(papers)} publications · {timespan}", f"{len(papers)} 篇论文 · {timespan}")
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="theme-color" content="#faf9f7">
  <meta name="description" content="{label('Research publications by Xin Wang on earthquakes, crustal deformation, and radar interferometry.', 'Xin Wang 关于地震、地壳形变与雷达干涉测量的研究论文。')}">
  <title>{title} · Xin Wang</title>
  <link rel="alternate" hreflang="en" href="publications.html">
  <link rel="alternate" hreflang="zh-CN" href="publications-zh.html">
  <link rel="stylesheet" href="style.css">
  <script src="site.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#main">{label('Skip to content', '跳至正文')}</a>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="{home}" aria-label="{label('Xin Wang home', 'Xin Wang 首页')}"><span lang="en">Xin Wang</span></a>
      <nav class="site-nav" aria-label="{label('Main navigation', '主导航')}">
        <a href="{home}">{label('Home', '首页')}</a>
        <a href="{home}#research">{label('Research', '研究')}</a>
        <a href="{publications}" aria-current="page">{label('Publications', '论文')}</a>
        <a href="{home}#news">{label('News', '动态')}</a>
        <a href="{home}#software">{label('Software', '软件')}</a>
        <a href="{home}#imagery">{label('Imagery', '影像')}</a>
        <a class="language-switch" href="{alternate}" hreflang="{other_lang}" lang="{other_lang}" aria-label="{label('切换到中文', 'Switch to English')}">{label('中文', 'EN')}</a>
      </nav>
    </div>
  </header>
  <main class="wrap papers-page" id="main">
    <div class="papers-intro">
      <h1>{title}</h1>
      <p class="papers-summary">{summary}</p>
      <div class="paper-links">
        <a class="bib-download" href="publications.bib" download>{label('Download BibTeX', '下载 BibTeX 书目')}</a>
        <a class="text-link" href="https://scholar.google.com/scholar?q=%22Near+instantaneously+triggered%22+OR+%22Interseismic+strain+accumulation+across+the+Tuolaishan%22+OR+%22interseismic+fault+slip+of+the+Lajishan+fault%22">{label('Search Google Scholar', '在 Google 学术检索')}</a>
      </div>
    </div>
    <div id="paper-filter-controls" hidden>
      <label for="paper-filter">{label('Search publications', '搜索论文')}</label>
      <input type="search" id="paper-filter" placeholder="{label('Title, author, journal, or year', '输入标题、作者、期刊或年份')}">
    </div>
    <p id="paper-count" role="status" aria-live="polite"></p>
{render_years(papers)}
  </main>
  <footer class="site-footer"><div class="wrap footer-inner"><a class="footer-brand" lang="en" href="{home}">Xin Wang</a><span>{label('Earthquake geodesy &amp; remote sensing', '地震大地测量与遥感')}</span></div></footer>
</body>
</html>
"""


if __name__ == "__main__":
    bibliography = read_papers((ROOT / "publications.bib").read_text(encoding="utf-8"))
    for filename, chinese in (("publications.html", False), ("publications-zh.html", True)):
        (ROOT / filename).write_text(render_page(bibliography, chinese), encoding="utf-8")
    print(f"Generated English and Chinese pages for {len(bibliography)} publications.")
