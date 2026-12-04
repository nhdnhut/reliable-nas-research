"""Make a compact, clickable reference list from verified metadata for cited papers."""
import csv
import re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
papers=list(csv.DictReader((root/'research/literature/papers.csv').open()))
manuscript=''.join((root/'paper'/n).read_text() for n in ['main.tex','supplementary.tex'])
used=set()
for group in re.findall(r'\\cite\{([^}]+)\}',manuscript):used.update(group.split(','))
assert used<={r['key'] for r in papers}
def esc(s):
    return s.replace('&',r'\&').replace('%',r'\%').replace('_',r'\_').replace('#',r'\#')
lines=[r'\begin{thebibliography}{99}',r'\footnotesize\setlength{\itemsep}{1pt}\setlength{\parskip}{0pt}']
for r in sorted(papers,key=lambda r:r['authors'].split(' and ')[0].split()[-1]):
    if r['key'] not in used:continue
    authors=r['authors'].replace(' and ',', ')
    lines.append(r'\bibitem{'+r['key']+'} '+esc(authors)+'. '+r'\href{'+r['url']+'}{'+esc(r['paper'])+'}. '+r'\emph{'+esc(r['venue'])+'}, '+r['year']+'.')
lines.append(r'\end{thebibliography}')
(root/'paper/bibliography.tex').write_text('\n'.join(lines)+'\n')
