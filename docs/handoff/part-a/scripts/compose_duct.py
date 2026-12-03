from PIL import Image, ImageOps, ImageDraw, ImageFont
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def crop(p, pad=40):
    im = Image.open(p).convert('RGB'); bb = ImageOps.invert(im.convert('L')).point(lambda v: 255 if v > 8 else 0).getbbox()
    return im.crop((max(bb[0] - pad, 0), max(bb[1] - pad, 0), min(bb[2] + pad, im.width), min(bb[3] + pad, im.height)))
H = 980
ims = [crop('d0.png'), crop('d1.png'), crop('d_section.png', 20)]
ims = [i.resize((int(i.width * H / i.height), H)) for i in ims]
caps = ['Outside, −X / −Y: no bulges', 'Cutaway', '']
top, bot, gap = 120, 70, 30
W = sum(i.width for i in ims) + gap * (len(ims) + 1)
c = Image.new('RGB', (W, H + top + bot), 'white'); d = ImageDraw.Draw(c)
d.text((gap, 28), 'SLDP 45 part A Rev G, duct variant (concept): internal intake duct M, longer vents, no covers', font=ImageFont.truetype(FB, 34), fill=(25, 25, 30))
d.text((gap, 74), 'Orange: duct M (drops in from the top, 3× M3 at z 104)   Red: MG90S servos   Grey: K-9 gimbal, TVC-003 tube + EDF   Clearance at ±10° on both axes: ≥ 1.48 mm', font=ImageFont.truetype(F, 22), fill=(90, 90, 100))
x = gap
for im, cap in zip(ims, caps):
    c.paste(im, (x, top)); f = ImageFont.truetype(F, 22); w = d.textlength(cap, font=f)
    d.text((x + (im.width - w) / 2, top + H + 18), cap, font=f, fill=(40, 40, 50)); x += im.width + gap
c.save('SLDP-ST-008_partA-revG-duct_concept_render.png'); print(c.size)
