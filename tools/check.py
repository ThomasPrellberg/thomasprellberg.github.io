#!/usr/bin/env python3
"""Offline consistency checks for all generated pages and the bibliography."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote, parse_qs
from collections import Counter
import json, re
from graphics import ROOT

docs=ROOT/'docs'
pubs=json.loads((ROOT/'data/publications.json').read_text(encoding='utf-8'))
theses=json.loads((ROOT/'data/theses.json').read_text(encoding='utf-8'))
authors=Counter(author for p in pubs for author in p['authors'] if author!='T. Prellberg')

class Page(HTMLParser):
    def __init__(self,path):
        super().__init__()
        self.ids=set()
        self.links=[]
        self.records=[]
        self.heading=0
        self.feed(path.read_text(encoding='utf-8'))
        self.close()
    def handle_starttag(self,tag,attrs):
        attr=dict(attrs)
        if tag=='h1': self.heading+=1
        if 'id' in attr:
            assert attr['id'] not in self.ids,attr['id']
            self.ids.add(attr['id'])
        if tag=="img": assert 'alt' in attr
        if 'href' in attr: self.links.append(attr['href'])
        if 'src' in attr: self.links.append(attr['src'])
        if attr.get('class')=='record': self.records.append(attr['id'])

pages={path.name:Page(path) for path in docs.glob('*.html')}
count=0
for name,page in pages.items():
    assert page.heading==1,name
    for href in page.links:
        u=urlsplit(href)
        if u.scheme:
            assert u.scheme in ('https','mailto') and ' ' not in href,href
            continue
        target=u.path or name
        assert (docs/target).is_file(),(name,href)
        if u.fragment: assert unquote(u.fragment) in pages[target].ids,(name,href)
        if 'author' in parse_qs(u.query):
            assert parse_qs(u.query)['author'][0] in authors
        count+=1
assert len(authors)==sum('?author=' in url for url in pages['people.html'].links)
records=pages['publications.html'].records
bib=(docs/'prellberg.bib').read_text(encoding='utf-8')
assert len(pubs)+len(theses)==len(records)==len(set(re.findall(r'^@\w+\{([^,]+),',bib,re.M)))
for p in pubs:
    assert 'T. Prellberg' in p['authors'] and p['title'] and isinstance(p['year'],int)
    for k,prefix in [('doi','https://doi.org/'),('arxiv','https://arxiv.org/abs/'),('pdf','')]:
        if p.get(k): assert prefix+p[k] in pages['publications.html'].links
for file in docs.glob('assets/*.css'):
    for url in re.findall(r'url\(([^)]+)\)',file.read_text()):
        assert (file.parent/url).is_file()
print(f'{count} internal links and assets, {len(authors)} coauthors, {len(records)} bibliography entries. Checks passed.')
