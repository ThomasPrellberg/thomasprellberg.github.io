#!/usr/bin/env python3
"""Build the static site. Run with Python 3.9 or newer from any directory."""
import json
import re
import unicodedata
from collections import Counter
from html import escape as esc
from itertools import groupby
from urllib.parse import quote
from graphics import build as graphics, ROOT

SITE=ROOT/'docs'
DATA=ROOT/'data'
SCHOLAR='https://scholar.google.com/citations?user=eE4RxbAAAAAJ&hl=en'
ARXIV='https://arxiv.org/search/?query=Prellberg%2C+Thomas&searchtype=author&abstracts=show&order=-announced_date_first&size=200'
ORCID='https://orcid.org/0000-0003-0519-6762'
GH='https://github.com/ThomasPrellberg'
QM='https://www.qmul.ac.uk/maths/profiles/prellbergt.html'
CCS='https://www.seresearch.qmul.ac.uk/ccs/people/tprellberg/'
EMAIL='t.prellberg@qmul.ac.uk'
NTIL='https://thomasprellberg.github.io/ntil/'
PAGES={'index':'Home','research':'Research','publications':'Publications','projects':'Projects','people':'People','talks':'Talks & media'}

def icon(name):
    d={
      'out':'M5 15 15 5M5 5h10v10',
      'next':'M2 10H18M11 3l7 7-7 7',
      'top':'M10 18V2M3 9l7-7 7 7',
      'mail':'M2 4h16v12H2zM2 5l8 6 8-6',
      'search':'M14 8.3a5.8 5.8 0 1 1-11.6 0 5.8 5.8 0 1 1 11.6 0ZM12.5 12.5 18 18',
      'download':'M10 2v10M5.5 8l4.5 4.5L14.5 8M3 13v4h14v-4',
      'menu':'M2 5h16M2 10h16M2 15h16',
      'scholar':'M1 7l9-5 9 5-9 5zM4 9v5q6 5 12 0V9M18.7 7v7',
      'arxiv':'M3 2l14 16M3 18 16 3M8 7l5 7',
      'orcid':'M18.5 10a8.5 8.5 0 1 0-17 0 8.5 8.5 0 1 0 17 0 M6.2 8.8v5 M6.2 6v.1M9.5 6.5H11a3.6 3.6 0 0 1 0 7.2H9.5Z',
      'github':'M6.4 18c-6.4-2.2-6.5-11-.9-14.3A9 9 0 0 1 18.4 10a8.6 8.6 0 0 1-5 8v-2.7c0-.6-.2-1.2-.8-1.7 2.3-.3 4-1.1 4-4.1 0-1-.4-1.9-1-2.6.2-.8.2-1.6-.1-2.3-.8.1-1.7.6-2.6 1.2a9.7 9.7 0 0 0-5.4 0C6.7 5.2 5.8 4.7 5 4.6c-.3.7-.3 1.5-.1 2.3-.7.8-1 1.6-1 2.6 0 3 1.7 3.8 4 4.1-.4.3-.7.7-.8 1.3-2.1 1-2.7-.4-3.4-1.1M7.1 15v3',
    }[name]
    return f'<svg class="i i-{name}" width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"/></svg>'

def link(url,label,cls='',arrow=''):
    return f'<a href="{esc(url)}" class="{cls}">{esc(label)}{icon(arrow) if arrow else ""}</a>'

def profiles():
    return '<div class="profiles">'+''.join(f'<a href="{esc(u)}">{icon(i)}{s}</a>' for i,u,s in
        [('scholar',SCHOLAR,'Google Scholar'),('arxiv',ARXIV,'arXiv'),('orcid',ORCID,'ORCID'),('github',GH,'GitHub')])+'</div>'

def page(name,description,body):
    title='Thomas Prellberg · Professor of Mathematics' if name=='index' else PAGES[name]+' · Thomas Prellberg'
    menu=''
    for k,v in PAGES.items():
        cur=' aria-current="page"' if k==name else ''
        menu+=f'<a href="{k}.html"{cur}>{esc(v)}</a>'
    (SITE/(name+'.html')).write_text(f'''<!doctype html>
<html lang="en-GB"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="theme-color" content="#fbfaf7">
<link rel="icon" href="assets/mark.svg" type="image/svg+xml">
<link rel="preload" href="assets/source-serif-4.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
<script defer src="assets/site.js"></script></head>
<body id="top" class="{name}">
<a href="#content" class="skip">Skip to content</a>
<header><div class="wrap bar">
<a class="wordmark" href="index.html"><img src="assets/mark.svg" width="37" height="37" alt="">Thomas Prellberg</a>
<button id="toggle" class="js" aria-controls="nav" aria-expanded="false">{icon('menu')} Menu</button>
<nav id="nav" aria-label="Main">{menu}
<a class="contact" href="#contact">{icon('mail')}Contact</a></nav></div></header>
<main id="content" class="wrap">{body}</main>
<footer id="contact" tabindex="-1"><div class="wrap">
<div class="foot">
<div><h2>Contact</h2><a class="email" href="mailto:{EMAIL}">{icon("mail")}{EMAIL}</a></div>
<address>School of Mathematical Sciences<br>Queen Mary University of London<br>Mile End Road, London E1 4NS, UK</address>
<div>Office MB-523<br>Mathematical Sciences Building<br>{link(QM,'Queen Mary profile','textlink','out')}</div></div>
<div class="base"><span>© Thomas Prellberg</span>{profiles()} {link('#top','Back to top','textlink','top')}</div>
</div></footer></body></html>\n''',encoding='utf-8')

def normal(s):
    return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
def abspath(p):
    if p.get('doi'): return 'https://doi.org/'+p['doi']
    if p.get('arxiv'): return 'https://arxiv.org/abs/'+p['arxiv']
    return p.get('url') or p.get('qmro') or p.get('pdf') or p['ps']
def kind(p):
    if p.get('type')=='thesis': return 'Theses'
    if p.get('type') in ('workshop','proceedings-article'): return 'Conference papers'
    if p.get('type')=='book-chapter': return 'Chapters'
    if not p.get('venue') or p.get('venue','').lower().startswith(('preprint','arxiv','unpublished')): return 'Preprints'
    return 'Articles'
def when(p):
    return p.get('online') or p.get('date') or str(p['year'])
def slug(p):
    if p.get('arxiv'): return 'arxiv-'+p['arxiv'].replace('/','-')
    if p.get('legacy'): return 'paper-'+str(p['legacy'])
    return 'p-'+re.sub('[^a-z0-9]+','-',normal(p['title']))[:45].strip('-')
def authors(p):
    a=p['authors']
    return esc(', '.join(a[:-1])+(' and ' if len(a)>1 else '')+a[-1])
def resource_links(p):
    links=[]
    if p.get('doi'): links.append(link('https://doi.org/'+p['doi'],'DOI','','out'))
    if p.get('arxiv'): links.append(link('https://arxiv.org/abs/'+p['arxiv'],'arXiv','','out'))
    if p.get('pdf'): links.append(link(p['pdf'],'PDF','','out'))
    elif p.get('arxiv'): links.append(link('https://arxiv.org/pdf/'+p['arxiv'],'PDF','','out'))
    elif p.get('qmro'): links.append(link(p['qmro'],'QMUL','','out'))
    elif p.get('ps'): links.append(link(p['ps'],'PostScript','','download'))
    if p.get('url'): links.append(link(p['url'],'Workshop' if p.get('type')=='workshop' else 'Source','','out'))
    if p.get('companion'): links.append(link(p['companion'],'Code' if p['arxiv']=='2602.07751' else 'Certificate','','out'))
    return ' '.join(links)
def bibtex(p):
    typ={'Chapters':'incollection','Conference papers':'inproceedings','Articles':'article','Preprints':'misc','Theses':'phdthesis'}[kind(p)]
    fields={'author':' and '.join(p['authors']),'title':'{'+p['title']+'}','year':p['year']}
    if typ=='misc': fields['howpublished']='arXiv:'+p['arxiv']
    if typ in ['incollection','inproceedings']: fields['booktitle']=p.get('booktitle') or p.get('journal') or p['venue']
    elif typ=='phdthesis':
        fields.update(school='Virginia Tech' if p.get('pdf') else 'TU Clausthal',type='PhD thesis' if p.get('pdf') else 'Habilitation thesis')
    elif typ=='article':
        if p.get('journal'): fields['journal']=p['journal']
        else: fields['note']=p.get('venue')
    for k,out in [('publisher','publisher'),('volume','volume'),('issue','number'),('pages','pages'),('doi','doi')]:
        if p.get(k): fields[out]=p[k]
    if p.get('arxiv'): fields.update(eprint=p['arxiv'],archivePrefix='arXiv')
    fields['url']=abspath(p)
    def tex(s):
        s=str(s).replace('Ãₙ',r'$\widetilde{A}_n$').replace('θ',r'$\theta$').replace('β',r'$\beta$')
        s=s.replace('−1/4','$-1/4$').replace('−1/3','$-1/3$').replace('Ł',r'{\L}').replace('è',r"{\`e}").replace('ü',r'{\"u}')
        return s.replace('–','--').replace('&',r'\&').replace('%',r'\%').replace('#',r'\#')
    return '@'+typ+'{Prellberg'+str(p['year'])+'-'+slug(p)+',\n'+',\n'.join(f'  {k} = {{{tex(v) if k not in ("url","doi") else v}}}' for k,v in fields.items())+'\n}'

def citation(p):
    venue=p.get('venue') or 'Preprint'
    if kind(p)=='Preprints' and p.get('arxiv'): venue='arXiv:'+p['arxiv']+' · Preprint'
    if p.get('online') and str(p['year'])>p['online'][:4]: venue+=' · Online '+p['online'][:4]
    return esc(venue)

def record(p):
    key=slug(p)
    return f'''<article class="record" id="{key}" data-kind="{kind(p)}" data-year="{p["year"]}" data-authors="{esc('|'.join(p['authors']))}" data-ids="{esc(' '.join(str(p.get(k,'')) for k in ('doi','arxiv')))}">
<h3><a href="{esc(abspath(p))}">{esc(p['title'])}</a></h3>
<p class="by">{authors(p)}</p><p class="venue">{citation(p)}</p>
<div class="resources">{resource_links(p)}<details><summary>BibTeX</summary>
<div class="bib"><button class="copy js">Copy</button><pre>{esc(bibtex(p))}</pre></div></details></div></article>'''

def publications(allpub):
    sections=''
    for year,items in groupby(allpub,key=lambda p:p['year']):
        sections+=f'<section class="year"><h2>{year}</h2><div>'+''.join(map(record,items))+'</div></section>'
    years=sorted({p['year'] for p in allpub},reverse=True)
    def options(values):
        return ''.join(f'<option>{esc(str(v))}</option>' for v in values)
    page('publications','Search Thomas Prellberg’s publications, preprints and theses by topic, coauthor or year. Download BibTeX and find open manuscripts.',
    f'''<div class="intro"><h1>Publications</h1><p>Search by title, coauthor or journal. Each entry brings together the published paper, preprint and supporting code where available.</p>
    <div class="links">{link(SCHOLAR,"Google Scholar","","out")}{link(ARXIV,"arXiv","","out")}{link(ORCID,"ORCID","","out")}
    <a href="prellberg.bib" download>{icon('download')}Download BibTeX</a></div></div>
    <div id="filters" class="js"><div class="controls">
    <label class="query">{icon('search')}<input type="search" id="q" placeholder="Search titles, authors, journals, DOI…" aria-label="Search publications"></label>
    <select id="year" aria-label="Year"><option value="">All years</option>{options(years)}</select>
    <select id="kind" aria-label="Publication type"><option value="">All types</option>{options(sorted({kind(p) for p in allpub}))}</select>
    </div>
    <div class="status"><span role="status" id="results"></span><button id="reset" hidden>Clear filters</button></div></div>
    <div id="empty" hidden>No publications match these filters. Try a surname or a shorter phrase.</div>
    {sections}''')
    (SITE/'prellberg.bib').write_text('\n\n'.join(map(bibtex,allpub))+'\n',encoding='utf-8')

def home(pubs):
    rows=''
    for p in sorted(pubs,key=when,reverse=True)[:4]:
        d=when(p)
        month='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[int(d[5:7])-1]+' ' if len(d)>=7 else ''
        rows+=f'''<article class="recent"><time datetime="{d}">{month}{d[:4]}</time>
        <div><h3><a href="publications.html#{slug(p)}">{esc(p["title"])}</a></h3>
        <div class="mini"><span>{esc(p.get("journal") or ("Preprint" if kind(p)=="Preprints" else p["venue"]))}</span>{resource_links(p)}</div></div></article>'''
    page('index','Thomas Prellberg, Professor of Mathematics at Queen Mary University of London. Research in combinatorics, statistical mechanics and computational mathematics.',
    f'''<section class="hero"><div class="hero-text"><h1>Thomas Prellberg</h1>
    <p class="position">Professor of Mathematics <span>at </span>{link(QM,'Queen Mary University of London')}</p>
    <p class="bio">I work in combinatorics and statistical mechanics. I count lattice paths, study how polymers fold, and try to put as many points as possible on a square grid with no three on a line.</p>
    {profiles()}</div>
    <div class="portrait"><img class="walk" src="assets/lattice.svg" width="488" height="360" alt=""><img class="photo" src="assets/thomas-prellberg.webp" width="270" height="270" alt="Thomas Prellberg"></div></section>
    <div class="home-grid">
    <section><div class="section-head"><h2>Recent papers</h2>{link('publications.html','All publications','textlink','next')}</div>
    {rows}</section>
    <aside class="spotlight"><div class="eyebrow"><i></i> Featured project</div>
    <a href="{NTIL}#n=24" class="mini-board"><img src="assets/grid24.svg" width="180" height="180" alt="48 points on a 24 by 24 grid, with no three collinear. Explore this configuration."></a>
    <h2>No three in line</h2>
    <p>These 48 points fill a 24 × 24 grid to capacity. Browse the catalogue to see which larger grids still have room for improvement.</p>
    {link(NTIL,'Explore the catalogue','textlink','out')}</aside></div>
    <section class="pathway"><h2>About me</h2><div><p>I joined Queen Mary in 2004. I’m based in the {link('https://www.seresearch.qmul.ac.uk/ccs/','Centre for Complex Systems')} in the School of Mathematical Sciences. My PhD at Virginia Tech was on dynamical systems, and my habilitation at TU Clausthal was on lattice models of polymers and vesicles.</p>
    <div class="links">{link('research.html','Research interests','','next')}{link('people.html','Students and collaborators','','next')}</div></div></section>''')

def puburl(ref):
    return 'publications.html#'+('paper-'+str(ref) if isinstance(ref,int) else 'arxiv-'+ref.replace('/','-'))

def entry(heading,body,refs):
    return f'''<section class="entry"><h2>{esc(heading)}</h2><div><p>{body}</p><div class="links">'''+''.join(link(url,s,'','out' if url.startswith('https:') else 'next') for s,url in refs)+'</div></div></section>'

def research():
    body='''<div class="intro"><h1>Research</h1><p>Much of my work starts with a counting problem. Sometimes I can find a generating function. Sometimes I grow a few million random walks.</p></div>'''
    body+=entry('Walks and polymers','A walk on a lattice that never visits a site twice is a simple model of a polymer. It can get trapped well before it reaches the length I want. With Jarosław Krawczyk I developed flatPERM, a Monte Carlo method that prunes some walks and makes copies of others. By keeping track of their weights we can sample a wide range of lengths and energies in a single run.',
          [('The flatPERM paper',puburl('cond-mat/0312253')),('Polymer sampling','publications.html?q=polymer')])
    body+=entry('Does it matter which way a wall faces?','On the square lattice a polymer can take several steps along a horizontal wall. At a diagonal wall it has to step away between contacts. In simulations of collapsing polymers we found a compact globule attached to the diagonal wall. We could produce the same phase at a horizontal wall simply by forbidding consecutive steps along it.',
          [('The original puzzle',puburl('1904.11922')),('Longer simulations',puburl('2305.09803'))])
    body+=entry('Lattice paths and partitions','Draw a mountain range in up and down steps. How much area lies beneath it? How much water can it hold? These questions lead to refined counts of Dyck paths. Another question, about the signs of coefficients of certain polynomials, took me back to a conjecture Dennis Stanton and I made in 2003.',
          [('Water capacity',puburl('2606.08834')),('Our 2003 paper',puburl(41)),('The positivity conjecture',puburl('2610.26878'))])
    body+=entry('No three in line',f'My first paper, written as an undergraduate with Heiko Harborth and Philipp Oertel, was about grids of side 17 and 19. Each row can contain at most two points. Can we put two in every row without placing three on any line? On a 78 × 78 grid the answer is {link(NTIL+"#n=78","yes")}. For much larger grids I am interested in how many points we can guarantee, whatever the size.',
          [('The first paper',puburl(1)),('A wavefront construction',puburl('2612.12629')),('Code and configurations','projects.html')])
    body+=entry('Asymptotic enumeration','How many rectangular arrays of zeros and ones contain exactly <em>n</em> ones and have no empty row or column? Even the dimensions of the array are free. With Peter Cameron and Dudley Stark I found three ways to obtain the leading asymptotic behaviour. A different counting problem, arising from the recursive Takeuchi function, leads to Bell numbers and the Lambert <em>W</em> function.',
          [('Incidence matrices',puburl('math/0511008')),('Takeuchi numbers',puburl('math/0005008')),('The constant on MathWorld','https://mathworld.wolfram.com/Takeuchi-PrellbergConstant.html')])
    page('research','Thomas Prellberg on self-avoiding walks, flatPERM, polymers, partitions, lattice paths and no three in line.',body)

def projects():
    wave=GH+'/no-three-in-line-wavefront-certificate'
    body=f'''<div class="intro"><h1>Projects</h1><p>For the no-three-in-line problem, a list of coordinates can serve as a proof. These are some of my constructions and the programs I use to find or check them.</p></div>
    <section class="feature"><div><div class="eyebrow"><i></i> Interactive catalogue</div>
    <h2>156 points on a 78 × 78 grid</h2>
    <p>There are exactly two points in each row and column. The arrangement has quarter-turn symmetry. Checking the other slopes takes a little more work.</p>
    <p>My catalogue collects lower bounds by grid size. You can inspect a configuration, download its coordinates in run-length encoded form, or submit an improvement.</p>
    <div class="links">{link(NTIL+'#n=78','Open this grid','','out')}{link(NTIL+'#n=64000','Try 64,000 × 64,000','','out')}</div></div>
    <a href="{NTIL}#n=78"><img src="assets/grid78.svg" width="320" height="320" alt="A quarter-turn symmetric configuration of 156 points with no three on a line"></a></section>'''
    body+=entry('Searching finite grids','The search can be expressed as a system of constraints, one for each relevant line. The code includes a direct formulation, a smaller formulation that exploits rotational symmetry, and a separate check of the coordinates.',
      [('CP-SAT code',GH+'/no-three-in-line---CP-SAT'),('Journal article',puburl('2602.07751')),('Catalogue source',GH+'/ntil')])
    body+=entry('A wavefront construction',f'For a grid of side <em>n</em>, write <em>D</em>(<em>n</em>) for the largest number of points we can place. Theorem 2 of my {link("https://arxiv.org/abs/2612.12629","wavefront paper")} lets us choose a density and an order in which to visit sites. A small 6 × 6 example illustrates the method. A separate calculation with a 40 × 40 density gives <span class="formula">lim inf<sub>n → ∞</sub> D(n)/n &gt; 1.56400215.</span>',
      [('Six-page note',wave+'/blob/main/manuscript/Sweep.pdf'),('Code and certificate',wave),('Tao’s catalogue','https://teorth.github.io/optimizationproblems/constants/98a.html')])
    body+=entry('On a checkerboard','What changes if the points must all lie on squares of the same colour? Constraints from rows, columns and the two diagonal directions already give useful upper bounds. The repository contains the rational data and a Python verifier for Theorem 4.5.',
      [('Checkerboard paper',puburl('2605.09215')),('Certificate',GH+'/checkerboard-no-three-in-line-certificate'),('Moment bounds',puburl('2609.12340'))])
    page('projects','Interactive no-three-in-line catalogue, finite grid constructions, wavefront and checkerboard certificates.',body)

def people(pubs):
    count=Counter(a for p in pubs for a in p['authors'] if a!='T. Prellberg')
    source='https://www.qmul.ac.uk/maths/postgraduate/postgraduate-research/phd-projects/current-phd-projects/'
    article='https://www.seresearch.qmul.ac.uk/news/5792/a-120-year-old-puzzle-a-new-world-record-and-a-student-project/'
    body=f'''<div class="intro"><h1>People</h1><p>I supervise research students in the School of Mathematical Sciences at Queen Mary. If you’re interested in a PhD, please {link("mailto:"+EMAIL,"get in touch")}.</p></div>'''
    body+=entry('PhD projects','My projects cover computer-assisted mathematical discovery, polymers and phase transitions, and positivity in algebraic combinatorics. Queen Mary’s project pages give further details, including application dates and funding.',
       [('Project descriptions',source+'cs--prof-thomas-prellberg/'),('Applications and funding',source+'complex-systems-phd-projects/')])
    old='https://webspace.maths.qmul.ac.uk/t.prellberg/'
    students=[('Tom Roberts','Stochastic sampling techniques for lattice animals','https://qmro.qmul.ac.uk/bitstreams/190a8484-3ebe-4a7d-9d54-45d65083bf1f/download'),('Anum Khalid','Generalised directed lattice paths in a strip',old+'khalid.pdf'),('Nils Haug','Scaling in lattice models of vesicles and polymers',old+'haug.pdf'),('Paul Mortimer','Lattice path enumeration on restricted domains',old+'mortimer.pdf')]
    body+='<section class="entry"><h2>Selected doctoral theses</h2><div><ul class="students">'+''.join(f'<li><strong>{s}</strong>{link(u,t,"","out")}</li>' for s,t,u in students)+'</ul></div></section>'
    internships='https://www.seresearch.qmul.ac.uk/news/5573/summer-research-internships-for-undergraduate-students/'
    body+=f'''<section class="entry"><h2>Undergraduate research</h2><div>
    <article><h3>Ivet Lobo · 2026</h3>
    <p>In her {link(internships,"summer research project")}, Ivet compared AI and machine learning methods with integer optimisation for combinatorial search.</p></article>
    <article><h3>Pranav Ramanathan · 2025</h3>
    <p>Pranav began working on the no-three-in-line problem as a {link(article,"STRIDE intern at Queen Mary")}. The project led to a {link(puburl("2512.11469"),"joint paper")} comparing classical optimisation, transformers and reinforcement learning.</p></article>
    </div></section>'''
    body+='<section class="collab" id="coauthors"><h2>Coauthors</h2><p>Choose a name to see our joint papers.</p><ul>'
    def surname(name): return normal(re.sub(r'^([A-Z]\. )+','',name))
    for a in sorted(count,key=surname):
        body+=f'<li><a href="publications.html?author={quote(a)}">{esc(a)}<span>{count[a]}</span></a></li>'
    body+='</ul></section>'
    page('people','PhD opportunities, undergraduate research, former students and a linked index of coauthors.',body)

def talks():
    old='https://webspace.maths.qmul.ac.uk/t.prellberg/'
    body='''<div class="intro"><h1>Talks &amp; media</h1><p>A selection of lectures, interviews and articles, from approximate counting to a conversation about choreography.</p></div>'''
    body+=entry('Approximate counting','How do you count a set of objects when there are far too many to list? My inaugural lecture at Queen Mary introduces the ideas behind approximate counting.',
      [('Watch the lecture','https://www.youtube.com/watch?v=vtOIc-Sqv10'),('Lecture slides',old+'talks/inaugural.pdf')])
    media=[('Scientific American','This beguiling chessboard math problem is still puzzling after 120 years','https://www.scientificamerican.com/article/this-beguiling-chessboard-math-problem-is-still-puzzling-after-120-years/'),('Queen Mary','A 120-year-old puzzle, a new world record and a student project','https://www.seresearch.qmul.ac.uk/news/5792/a-120-year-old-puzzle-a-new-world-record-and-a-student-project/'),('The Conversation Series','A conversation with choreographer Alexander Whitley','https://conversations.qmul.ac.uk/conversations/thomas-and-alexander/'),('SBS Australia','Radio interview, July 2002 (MP3)',old+'interview.mp3')]
    slides=[('2019','Adsorption of 2D polymers with two- and three-body self-interactions','triangular_adsorption'),('2018','Lattice path counting, where enumerative combinatorics and statistical mechanics meet','dagstuhl'),('2014','An overview of polymer sampling methods','saskatoon'),('2013','The combinatorics of the leading root of Ramanujan’s (and related) functions','ramanujan'),('2005','Four ways of counting incidence matrices','incidence')]
    for title,group in [('In the media',media),('Selected slides',[(year,t,old+'talks/'+f+'.pdf') for year,t,f in slides])]:
        body+='<section class="entry"><h2>'+title+'</h2><div class="talklist">'+''.join(f'<article><span>{year}</span>{link(u,t,"","out")}</article>' for year,t,u in group)+'</div></section>'
    body+=f'<div class="archive">{link(old+"downloads.html","Earlier talks on my old website","textlink","out")}</div>'
    page('talks','Selected talks and slides by Thomas Prellberg, his inaugural lecture on approximate counting, interviews and press.',body)

if __name__=='__main__':
    graphics()
    pubs=json.loads((DATA/'publications.json').read_text(encoding='utf-8'))
    theses=json.loads((DATA/'theses.json').read_text(encoding='utf-8'))
    for p in theses: p['type']='thesis'
    allpub=sorted(pubs+theses,key=lambda p:(p['year'],p.get('date',''),p.get('legacy',0)),reverse=True)
    for key in ('arxiv','doi','legacy'):
        values=[p[key] for p in allpub if p.get(key)]
        assert len(values)==len(set(values)),key
    assert len(set(map(slug,allpub)))==len(allpub)
    home(pubs)
    publications(allpub)
    research()
    people(pubs)
    projects()
    talks()
    print(f'Built {len(PAGES)} pages, {len(pubs)} works and {len(theses)} theses.')
