# Thomas Prellberg · academic website

This is a self-contained static site for GitHub Pages. Open **docs/index.html** in a browser to read it locally. The site includes the fonts, portrait, styles, search code, figures and bibliography. Links to articles, the catalogue and videos use the web.

## Preview and edit

Python 3.9 or newer is sufficient. There are no packages to install. From the project folder, run

    python3 tools/build.py
    python3 tools/check.py
    python3 -m http.server 8792 --bind 127.0.0.1 --directory docs

Open [the local preview](http://127.0.0.1:8792/). Reload the page after a rebuild.

- Edit **data/publications.json** to add a paper. Copy a similar record. Include the authors in publication order, the year, title, type and venue. A complete date in YYYY-MM-DD format helps order the latest papers. Use the journal issue year for published work. An earlier online publication date goes in the online field.
- When a preprint is published, update the existing record with the journal details and DOI, retaining its arXiv ID. The site then updates the home page, coauthor links, individual citations and downloadable BibTeX together.
- **data/theses.json** holds the two theses. **tools/build.py** contains the page text, one function per page. **docs/assets/site.css** and **docs/assets/site.js** contain the styling and browser behaviour. The build replaces the generated HTML, BibTeX and lattice diagrams.
- For a read-only check for new papers or changed DOIs, run **python3 tools/check_arxiv.py**. It uses the public arXiv author feed. Review hits by hand, including possible namesakes. Nothing is scheduled and no records are added automatically.
- The offline checks validate local links and anchors, bibliography keys, author links and asset references. The build independently checks the coordinates of both grid illustrations for collinear triples.

For GitHub Pages, the intended repository is ThomasPrellberg/ThomasPrellberg.github.io. The publishing folder is **docs** on **main**. The separate no-three-in-line repository and the two legacy sites are independent.

## Sources and editorial choices

First reconciliation on 14 December 2026. The publication list contains 135 works, with 113 DOI links and 101 arXiv links. The two theses are separately identified. The 118 older paper links lead to the original Queen Mary manuscripts. No archive of third-party journal files is bundled here.

- [Original list](https://webspace.maths.qmul.ac.uk/t.prellberg/list.html) and [archived mirror](https://prellberg.github.io/list.html). The legacy field preserves numbering. The undated “in preparation” placeholder at 80 is omitted.
- [arXiv author search](https://arxiv.org/search/?query=Prellberg%2C+Thomas&searchtype=author&size=200), [Google Scholar](https://scholar.google.com/citations?user=eE4RxbAAAAAJ&hl=en), [Queen Mary research profile](https://www.seresearch.qmul.ac.uk/ccs/people/tprellberg/) and [Crossref](https://search.crossref.org/). Duplicate versions and unconfirmed Scholar fragments are excluded.
- The first journal article is indexed under [1989](https://dblp.org/db/journals/dm/dm73.html) for the 1988/89 issue. The constraint programming paper was published online in 2026 and assigned to [volume 225 in 2027](https://doi.org/10.1016/j.jcta.2026.106244).
- The [ICML workshop paper](https://openreview.net/forum?id=svadBHt6YN) and [Frontiers article](https://doi.org/10.3389/frai.2026.1799444) have different author lists. The [JCTA wedge paper](https://doi.org/10.1016/j.jcta.2007.08.003) uses the verified journal DOI. The identifier in the arXiv metadata points to a different work. Chapter 47 follows [volume XVII](https://link.springer.com/book/10.1007/b137808).
- [University profile and portrait](https://www.qmul.ac.uk/maths/profiles/prellbergt.html), [PhD topics](https://www.qmul.ac.uk/maths/postgraduate/postgraduate-research/phd-projects/current-phd-projects/cs--prof-thomas-prellberg/), [previous group page](https://webspace.maths.qmul.ac.uk/t.prellberg/group.html), [talks](https://webspace.maths.qmul.ac.uk/t.prellberg/downloads.html) and [research selections](https://webspace.maths.qmul.ac.uk/t.prellberg/report.html).
- [24 × 24 configuration](https://thomasprellberg.github.io/ntil/#n=24) from the Flammenkamp collection. [78 × 78 configuration](https://thomasprellberg.github.io/ntil/#n=78) by Thomas Prellberg. Both RLE files come from the [NTIL catalogue](https://github.com/ThomasPrellberg/ntil). The decorative walks are drawn directly on the square lattice.
- Source Serif 4 and DM Sans are hosted locally in Latin variable WOFF2 format from Fontsource. The SIL Open Font Licences are in **docs/assets**.
