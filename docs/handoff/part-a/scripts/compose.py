from PIL import Image, ImageOps, ImageDraw, ImageFont
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def crop(k, pad=40):
    im = Image.open(f'view{k}.png'); bb = ImageOps.invert(im.convert('L')).point(lambda v: 255 if v > 8 else 0).getbbox()
    return im.crop((max(bb[0] - pad, 0), max(bb[1] - pad, 0), min(bb[2] + pad, im.width), min(bb[3] + pad, im.height)))
ims = [crop(k) for k in (0, 1, 3, 2)]
H = 980; ims = [i.resize((int(i.width * H / i.height), H)) for i in ims]
caps = ['−X / −Y side', '+X / +Y side', 'Cutaway: servos inside the covers', 'From below the tail']
top, bot, gap = 120, 70, 30
W = sum(i.width for i in ims) + gap * (len(ims) + 1)
c = Image.new('RGB', (W, H + top + bot), 'white'); d = ImageDraw.Draw(c)
d.text((gap, 28), 'SLDP 45 part A Rev G (concept): longer vents, removable covers J + K, tail skirt + seal ring L', font=ImageFont.truetype(FB, 34), fill=(25, 25, 30))
d.text((gap, 74), 'Blue: covers J (−X window) and K (−Y notch pod)   Orange: tail skirt + seal ring L   Red: MG90S servos at neutral   Grey: TVC-003 tube + EDF', font=ImageFont.truetype(F, 22), fill=(90, 90, 100))
x = gap
for im, cap in zip(ims, caps):
    c.paste(im, (x, top)); w = d.textlength(cap, font=ImageFont.truetype(F, 24))
    d.text((x + (im.width - w) / 2, top + H + 18), cap, font=ImageFont.truetype(F, 24), fill=(40, 40, 50)); x += im.width + gap
c.save('SLDP-ST-008_partA-revG_concept_render.png'); print(c.size)
