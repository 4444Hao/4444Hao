"""Produce self-contained, theme-aware SVG and optional local PNG previews."""
from pathlib import Path
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET
import re
from PIL import Image, ImageDraw, ImageFont
from generate_ascii import generate_ascii

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
W, LEFT, RIGHT, END = 1200, 30, 478, 1168
S = 2
FONT_FAMILY = 'DejaVu Sans Mono, Consolas, Liberation Mono, monospace'

def font_file():
    for candidate in ('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 'C:/Windows/Fonts/consola.ttf', '/System/Library/Fonts/Menlo.ttc', 'DejaVuSansMono.ttf'):
        try:
            ImageFont.truetype(candidate, 24)
            return candidate
        except OSError:
            pass
    raise RuntimeError('Monospace font not found. Install DejaVu Sans Mono or Consolas, or use --svg-only.')

def sections(config, stats):
    groups = [(s['title'], [(str(k), str(v)) for k,v in s['rows']]) for s in config['sections'] if s.get('enabled', True)]
    labels = {'public_repos': 'Public repos', 'followers': 'Followers', 'since': 'Since', 'contributions': 'Contrib. total*', 'this_year': 'Contrib. ' + str(stats.get('contribution_year', 'YTD')) + '*'}
    if config['stats']['enabled']:
        rows = []
        for key in config['stats']['fields']:
            val = stats.get(key)
            rows.append((labels[key], f'{val:,}' if isinstance(val, int) else str(val) if val is not None else '--'))
        groups.append(('GitHub Stats', rows))
    return groups

class Canvas:
    def __init__(self, height, colors, png):
        self.h = height; self.c = colors
        for value in colors.values():
            if not re.fullmatch(r'#[0-9a-fA-F]{6}', value): raise ValueError('Invalid theme color')
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}">', '<title>ReachFor | Matrix Neofetch</title>', '<desc>ASCII portrait and profile data. Contribution counts are API-visible; unavailable values are shown as dashes.</desc>']
        self.im = Image.new('RGB', (W*S,height*S), colors['background']) if png else None
        self.d = ImageDraw.Draw(self.im) if self.im else None
        self.font = font_file() if png else None
        self.svg.append(f'<rect x="1" y="1" width="{W-2}" height="{height-2}" rx="13" fill="{colors["background"]}" stroke="{colors["border"]}"/>')
        if self.d: self.d.rounded_rectangle((S,S,(W-1)*S-1,(height-1)*S-1), radius=13*S, fill=colors['background'], outline=colors['border'], width=S)
    def line(self, x, y, end, color, dash=False):
        col = self.c[color]
        attr = ' stroke-dasharray="2 5"' if dash else ''
        self.svg.append(f'<path d="M{x:.3f} {y:.3f} H{end:.3f}" fill="none" stroke="{col}"{attr}/>')
        if self.d:
            if dash:
                for p in range(round(x*S), round(end*S), 7*S):
                    self.d.line((p,round(y*S),min(p+2*S,round(end*S)),round(y*S)), fill=col,width=S)
            else: self.d.line((round(x*S),round(y*S),round(end*S),round(y*S)),fill=col,width=S)
    def text(self, x, y, text, size, color, cell=None):
        if not text: return
        if any(ord(ch) < 32 for ch in text): raise ValueError('Control character in text')
        cell = cell or size * 0.60
        length = len(text)*cell
        col = self.c[color]
        self.svg.append(f'<text x="{x:.3f}" y="{y:.3f}" font-family="{FONT_FAMILY}" font-size="{size:.3f}" textLength="{length:.3f}" lengthAdjust="spacingAndGlyphs" fill="{col}" xml:space="preserve">{escape(text)}</text>')
        if self.d:
            # Render to an intermediate strip so PNG and SVG share the same advance.
            f = ImageFont.truetype(self.font, max(1, round(size*S)))
            ascent, descent = f.getmetrics()
            strip = Image.new('RGBA', (max(1,round(f.getlength(text))+4), ascent+descent+4))
            ImageDraw.Draw(strip).text((0,ascent),text,font=f,fill=col,anchor='ls')
            target = max(1,round(length*S))
            strip = strip.resize((target,strip.height),Image.Resampling.LANCZOS)
            self.im.paste(strip,(round(x*S),round(y*S)-ascent),strip)
    def save(self, mode):
        path = ASSETS / f'terminal-{mode}.svg'
        result = '\n'.join(self.svg + ['</svg>', ''])
        ET.fromstring(result)
        path.write_text(result,encoding='utf-8')
        if self.im: self.im.save(ASSETS / f'terminal-{mode}.png',optimize=True)

def render(config, stats, png=True):
    if stats.get('username') != config['username']: stats = {}
    groups = sections(config, stats)
    size, step, title_step = 18, 22, 24
    height = max(620, 100 + sum(title_step+step*len(rows)+6 for _,rows in groups) + 90)
    line_h = 7.0
    ascii_lines, cell = generate_ascii(ASSETS/'avatar-original.png',config['portrait'], 420, height-86,line_h)
    portrait_size = cell/0.60
    portrait_x = LEFT + (420-cell*len(ascii_lines[0]))/2
    portrait_top = (height - len(ascii_lines)*line_h)/2
    for mode in ('dark','light'):
        canvas = Canvas(height,config['theme'][mode],png)
        (ASSETS/f'ascii-{mode}.txt').write_text('\n'.join(ascii_lines)+'\n',encoding='utf-8')
        for idx, text in enumerate(ascii_lines):
            # Keep leading spaces for exact alignment, remove trailing blanks.
            canvas.text(portrait_x, portrait_top + idx*line_h + portrait_size, text.rstrip(), portrait_size, 'portrait', cell)
        canvas.text(RIGHT,49,config['display_name']+'@GitHub',26,'title')
        canvas.line(RIGHT,63,END,'border')
        y=91
        for title, rows in groups:
            canvas.text(RIGHT,y,title,18,'title')
            sep = RIGHT + len(title)*10.8+18
            if sep < END: canvas.line(sep,y-5,END,'border')
            y+=title_step
            for label,val in rows:
                # Avoid overlap even when config is changed; fail with clear message.
                lw=len(label)*size*.60; vw=len(val)*size*.60
                vx=END-vw
                if vx-(RIGHT+lw)<20: raise ValueError(f'Row too long: {label!r}; shorten the value in config.json')
                canvas.text(RIGHT,y,label,size,'label')
                canvas.line(RIGHT+lw+9,y-4,vx-9,'leader',True)
                canvas.text(vx,y,val,size,'value')
                y+=step
            y+=6
        if config['stats']['enabled'] and any(k in config['stats']['fields'] for k in ('contributions','this_year')):
            canvas.text(RIGHT,y,'* API-visible contributions; -- = unavailable',13,'label'); y+=24
        canvas.line(RIGHT,y-2,END,'border'); y+=24
        footer = config['footer']
        if len(footer)*9.6>END-RIGHT: raise ValueError('Footer too long')
        canvas.text(RIGHT,y,footer,16,'value'); y+=26
        canvas.text(RIGHT,y,'$ _',18,'title')
        if y+12>height: raise ValueError('Vertical overflow')
        canvas.save(mode)
    print(f'Rendered two themes: {W} x {height}, {len(ascii_lines[0])} x {len(ascii_lines)} characters')
