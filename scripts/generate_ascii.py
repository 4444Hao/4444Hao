"""Raster-to-ASCII with aspect-aware sampling of the original avatar."""
from PIL import Image, ImageOps

def generate_ascii(path, settings, width, height, line_height):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im)
    im = ImageOps.grayscale(bg.convert('RGB'))
    crop = settings['crop']
    if len(crop) != 4 or not (0 <= crop[0] < crop[2] <= 1 and 0 <= crop[1] < crop[3] <= 1):
        raise ValueError('Invalid normalized crop')
    im = im.crop(tuple(round(v * d) for v, d in zip(crop, (im.width, im.height, im.width, im.height))))
    cols = int(settings['columns'])
    ramp = settings['ramp']
    if not 40 <= cols <= 160 or not ramp.startswith(' ') or len(ramp) < 2 or not ramp.isascii():
        raise ValueError('Invalid portrait settings')
    cell = min(width / cols, height * im.width / im.height / cols)
    rows = max(1, round(im.height / im.width * cols * cell / line_height))
    sampled = im.resize((cols, rows), Image.Resampling.LANCZOS)
    lines = [''.join(ramp[round((255 - sampled.getpixel((x, y))) / 255 * (len(ramp)-1))] for x in range(cols)) for y in range(rows)]
    return lines, cell
