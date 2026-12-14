"""Reproducible illustrations on the square lattice. No third-party libraries."""
import re
from pathlib import Path
from math import gcd
from itertools import combinations

ROOT = Path(__file__).resolve().parents[1]
# Two self-avoiding walks alongside the portrait, given by their turns.
WALKS = [
    [(1,10),(1,8),(3,8),(3,9),(5,9),(5,7),(4,7),(4,5),(6,5),(6,6),
     (7,6),(7,3),(9,3),(9,4),(10,4),(10,2),(12,2),(12,1),(14,1)],
    [(26,4),(24,4),(24,6),(26,6),(26,8),(28,8),(28,7),(29,7),(29,10),
     (25,10),(25,12),(27,12),(27,14),(25,14),(25,13),(24,13),(24,16),
     (23,16),(23,18),(21,18),(21,20),(19,20),(19,19),(18,19),(18,21),(16,21)],
    [(2,15),(4,15),(4,13),(6,13),(6,16),(8,16),(8,18),(7,18),(7,19),
     (10,19),(10,18),(11,18),(11,20),(13,20)]
]

def lattice():
    seen = set()
    paths = ''
    for i, turns in enumerate(WALKS):
        x,y = turns[0]
        pts=[(x,y)]
        for a,b in turns[1:]:
            assert (x==a) ^ (y==b)
            while (x,y)!=(a,b):
                x+=(a>x)-(a<x)
                y+=(b>y)-(b<y)
                pts.append((x,y))
        assert not seen.intersection(pts) and len(set(pts))==len(pts)
        seen.update(pts)
        color=['#197e78','#197e78','#80b6b0'][i]
        d = ' '.join(f'{i*16},{j*16}' for i,j in turns)
        paths += f'<polyline points="{d}" stroke="{color}" fill="none" stroke-width="2.3" stroke-linejoin="round"/>'
        for x,y in pts:
            end = (x,y)==pts[0] if i!=1 else (x,y)==pts[-1]
            c = '#d15d38' if end and i!=2 else color
            paths += f'<circle cx="{16*x}" cy="{16*y}" r="{5.3 if end else 2.55}" fill="{c}"/>'
    return f'''<svg viewBox="-4 -4 488 360" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <defs><pattern id="lattice" width="16" height="16" x="-8" y="-8" patternUnits="userSpaceOnUse">
    <circle cx="8" cy="8" r="1.2" fill="#b2c9c6"/></pattern>
    <radialGradient id="fade"><stop offset=".58" stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/></radialGradient>
    <mask id="vignette"><ellipse cx="240" cy="176" rx="272" ry="193" fill="url(#fade)"/></mask></defs>
    <rect x="-3" y="-3" width="486" height="358" fill="url(#lattice)" mask="url(#vignette)"/>{paths}</svg>'''

def board(n):
    lines = (ROOT/'data'/f'{n}.rle').read_text().splitlines()
    x=y=0
    pts=[]
    for k,c in re.findall(r'(\d*)([bo$])',''.join(lines[1:])):
        k=int(k or 1)
        if c=='$':
            x=0
            y+=k
            continue
        if c=='o':
            pts.extend((i,y) for i in range(x,x+k))
        x+=k
    assert len(set(pts))==len(pts)==2*n and all(0<=a<n and 0<=b<n for a,b in pts)
    for x,y in pts:
        slopes=set()
        for a,b in pts:
            if (a,b)==(x,y): continue
            dx,dy=a-x,b-y
            d=gcd(dx,dy)*(-1 if dx<0 or (not dx and dy<0) else 1)
            slopes.add((dx//d,dy//d))
        assert len(slopes)==2*n-1
    grid=''.join(f'M{i},0V{n-1} M0,{i}H{n-1}' for i in range(n))
    dots=''.join(f'<circle cx="{x}" cy="{y}" r=".36"/>' for x,y in pts)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-0.6 -0.6 {n+.2} {n+.2}">
    <path stroke="#bcd7d2" stroke-width=".055" d="{grid}"/>
    <g fill="#086b65">{dots}</g></svg>'''

def build():
    base=ROOT/'docs'/'assets'
    (base/'lattice.svg').write_text(lattice())
    for n in (24,78): (base/f'grid{n}.svg').write_text(board(n))

if __name__=='__main__': build()
