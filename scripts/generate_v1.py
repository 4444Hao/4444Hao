"""Build static terminal artwork from the approved 06 ASCII portrait.
Run: python scripts/generate.py [--font path/to/monospace.ttf]
Requires Pillow. Does not use network services.
"""
from pathlib import Path
from argparse import ArgumentParser
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / 'assets'
W, H, S = 960, 520, 2
BG, GREEN, DIM, SOFT, LINE = '#07110b', '#8cf7a5', '#6fbe87', '#c4d9ca', '#204b31'
parser = ArgumentParser(description=__doc__)
parser.add_argument('--font', help='Path to a monospace TrueType font')
args = parser.parse_args()
for candidate in [args.font, '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 'C:/Windows/Fonts/consola.ttf', '/System/Library/Fonts/Menlo.ttc', 'DejaVuSansMono.ttf']:
    if not candidate: continue
    try:
        ImageFont.truetype(candidate, 24)
        font_path = candidate
        break
    except OSError:
        pass
else:
    raise SystemExit('Supply a monospace font with --font.')

im = Image.new('RGB', (W*S,H*S), BG)
d = ImageDraw.Draw(im)
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><title>ReachFor personal terminal</title><desc>Green ASCII portrait and personal terminal information.</desc>']

def rect(x,y,w,h,fill,stroke=None):
    d.rectangle((x*S,y*S,(x+w)*S-1,(y+h)*S-1), fill=fill, outline=stroke, width=S)
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"'+(f' stroke="{stroke}"' if stroke else '')+'/>')

def line(x1,y1,x2,y2,color=LINE):
    d.line((x1*S,y1*S,x2*S,y2*S),fill=color,width=S)
    svg.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" fill="none"/>')

def label(x,y,t,size=16,color=GREEN):
    font=ImageFont.truetype(font_path,size*S)
    d.text((x*S,y*S),t,font=font,fill=color,anchor='ls')
    svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans Mono, Consolas, monospace" font-size="{size}" fill="{color}" xml:space="preserve">{escape(t)}</text>')

rect(0,0,W,H,BG)
rect(1,1,W-2,H-2,BG,LINE)
# Reuse the selected 06 portrait without modifying its character map or palette.
px,py,pw,ph=24,57,338,439
portrait=Image.open(A/'avatar-ascii.png').convert('RGB')
im.paste(portrait.resize((pw*S,ph*S),Image.Resampling.LANCZOS),(px*S,py*S))
ET.register_namespace('', 'http://www.w3.org/2000/svg')
node=ET.parse(A/'avatar-ascii.svg').getroot()
node.attrib.update(x=str(px),y=str(py),width=str(pw),height=str(ph))
svg.append(ET.tostring(node,encoding='unicode'))
# Header and layout
for i,c in enumerate([GREEN,DIM,LINE]):
    rect(24+i*14,23,7,7,c)
label(80,31,'REACHFOR // PERSONAL TERMINAL',15,SOFT)
label(756,31,'IDENTITY / 01',14,DIM)
line(24,45,936,45)
line(384,65,384,474)
# Right side
label(414,88,'$ whoami',17,DIM)
label(414,133,'ReachFor',38,GREEN)
label(416,160,'@4444Hao',18,SOFT)
line(414,180,909,180)
label(414,213,'$ status',17,DIM)
label(414,244,'MODE       : EXPLORING',16,SOFT)
label(414,273,'INTERESTS  : AI / AUTOMATION',16,SOFT)
label(414,302,'WORKSPACE  : OBSIDIAN',16,SOFT)
line(414,325,909,325)
label(414,357,'$ cat philosophy.txt',17,DIM)
label(414,391,'There are more paths',20,GREEN)
label(414,419,'than the ones we can see.',20,GREEN)
label(414,463,'$ _',19,GREEN)
line(24,499,936,499)
label(27,512,'ASCII IDENTITY  /  MATRIX GREEN',10,DIM)
label(805,512,'SYSTEM ONLINE',10,DIM)
svg.append('</svg>')
(A/'terminal.svg').write_text('\n'.join(svg),encoding='utf-8')
im.save(A/'terminal.png',optimize=True)
print('Generated assets/terminal.svg and assets/terminal.png')
