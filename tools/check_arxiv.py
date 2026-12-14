#!/usr/bin/env python3
"""Read-only arXiv comparison. No data files are changed."""
from pathlib import Path
import json, re, sys
from xml.etree import ElementTree
from urllib.request import Request, urlopen

URL='https://export.arxiv.org/api/query?search_query=au%3APrellberg&start=0&max_results=500'
ROOT=Path(__file__).resolve().parents[1]
known={p['arxiv']:p for p in json.loads((ROOT/'data/publications.json').read_text(encoding='utf8')) if p.get('arxiv')}
if len(sys.argv)>1:
    xml=Path(sys.argv[1]).read_bytes()
else:
    with urlopen(Request(URL,headers={'User-Agent':'PrellbergBibliography/1.0 (t.prellberg@qmul.ac.uk)'}),timeout=35) as response:
        xml=response.read()
feed=ElementTree.fromstring(xml)
entries=feed.findall('{*}entry')
if not entries or len(entries)!=int(feed.findtext('{*}totalResults','0')):
    raise SystemExit('Incomplete arXiv response. Try again later.')
seen=set()
for e in entries:
    def field(tag):
        return ' '.join(e.findtext('{*}'+tag,'').split())
    authors=[' '.join(node.text.split()) for node in e.findall('{*}author/{*}name')]
    if not any(re.fullmatch(r'T(?:homas|\.?) Prellberg',name) for name in authors): continue
    key=re.sub(r'v[0-9]+$','',field('id').split('/abs/')[-1])
    seen.add(key)
    if key not in known:
        print('New candidate',key,field('title'),authors,field('published')[:10])
    elif field('doi') and field('doi').lower()!=known[key].get('doi','').lower():
        if key=='math/0609834' and field('doi').lower()=='10.1088/1742-6596/42/1/015': continue
        print('Check DOI',key,field('doi'),'against',known[key].get('doi','(none)'))
if not seen: raise SystemExit('No matching authors. Check arXiv before using this result.')
for key in sorted(set(known)-seen): print('Absent from feed, check manually',key)
print(f'{len(seen)} arXiv records checked. {len(seen-set(known))} new candidates. No changes made.')
