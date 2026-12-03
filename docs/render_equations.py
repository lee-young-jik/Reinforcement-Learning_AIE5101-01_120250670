"""Compile the README's saved display equations into portable PNGs."""
from pathlib import Path
import json,subprocess,tempfile
from PIL import Image,ImageChops
ROOT=Path(__file__).resolve().parent
items=json.loads((ROOT/'equations/source.json').read_text())
header=r'''\documentclass[12pt]{article}
\usepackage[paperwidth=240mm,paperheight=70mm,margin=8mm]{geometry}
\usepackage{kotex,amsmath,amssymb}
\pagestyle{empty}
\begin{document}
'''
body=[]
for text in items:
    if r'\qquad' in text:
        text=r'\begin{gathered}'+text.replace(r',\qquad',r'\\').replace(r'\qquad',r'\\')+r'\end{gathered}'
    body.append('\\[\n'+text+'\n\\]')
tex=header+'\n\\newpage\n'.join(body)+'\n\\end{document}\n'
(ROOT/'equations/equations.tex').write_text(tex)
with tempfile.TemporaryDirectory(prefix='merge-math-') as d:
    subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','-output-directory',d,str(ROOT/'equations/equations.tex')],check=True,stdout=subprocess.DEVNULL)
    subprocess.run(['pdftoppm','-png','-r','180',str(Path(d)/'equations.pdf'),str(Path(d)/'eq')],check=True)
    for i in range(1,len(items)+1):
        im=Image.open(Path(d)/f'eq-{i}.png').convert('RGB')
        bounds=ImageChops.difference(im,Image.new('RGB',im.size,'white')).getbbox()
        assert bounds
        crop=im.crop((max(0,bounds[0]-20),max(0,bounds[1]-20),min(im.width,bounds[2]+20),min(im.height,bounds[3]+20)))
        crop.save(ROOT/f'equations/eq-{i:02d}.png')
print('Rendered',len(items),'equations')
