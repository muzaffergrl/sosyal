from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import sys, os
SRC = sys.argv[1]; OUT = sys.argv[2]
F = 'C:/Windows/Fonts/'
def f(n, s): return ImageFont.truetype(F + n, s)
W, H = 1080, 1350
CREAM = (250, 245, 236); INK = (60, 30, 35); GOLD = (176, 138, 74)
picks = [('62_velvet-curtain', 'Velvet Curtain', 'Tiyatro perdesi açılır · kadife ve altın'),
         ('57_snowglobe-soiree', 'Snowglobe Soirée', 'Kış düğünü · kar küresi'),
         ('08_art-nouveau-lily', 'Art Nouveau Lily', 'Vitray zambaklar · zarif ve sanatsal'),
         ('67_starfall-hexafold', 'Starfall', 'Yıldızlı gece · kayan yıldız'),
         ('06_sky-lantern-festival', 'Sky Lantern', 'Gün batımı · dilek fenerleri'),
         ('61_passport-voyage', 'Passport Voyage', 'Seyahat temalı · pasaport ve bilet')]
def ctext(d, y, t, font, fill):
    w = d.textlength(t, font=font); d.text(((W - w) / 2, y), t, font=font, fill=fill)
# 1 kapak
bg = Image.open(f'{SRC}/62_velvet-curtain.jpg').convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(18))
bg = ImageEnhance.Brightness(bg).enhance(0.45)
d = ImageDraw.Draw(bg)
ctext(d, 430, 'Hangi davetiye', f('georgiai.ttf', 92), CREAM)
ctext(d, 545, 'sizin tarzınız?', f('georgiai.ttf', 92), CREAM)
ctext(d, 700, '6 tarz · 1\'den 6\'ya kadar', f('georgia.ttf', 46), (235, 215, 180))
ctext(d, 1150, 'Kaydırın  »', f('georgia.ttf', 44), CREAM)
bg.save(f'{OUT}/01_kapak.jpg', quality=92)
# 2-7 tasarımlar
for i, (fn, ad, ac) in enumerate(picks, 1):
    im = Image.open(f'{SRC}/{fn}.jpg').convert('RGB').resize((W, H))
    band = Image.new('RGBA', (W, 230), (250, 245, 236, 235))
    im.paste(band, (0, H - 230), band)
    d = ImageDraw.Draw(im)
    ctext(d, H - 205, f'{i}', f('georgiab.ttf', 54), GOLD)
    ctext(d, H - 140, ad, f('georgiab.ttf', 50), INK)
    ctext(d, H - 75, ac, f('georgia.ttf', 36), (95, 70, 70))
    im.save(f'{OUT}/{i+1:02d}_{fn[3:]}.jpg', quality=92)
# 8 kapanış
im = Image.new('RGB', (W, H), CREAM); d = ImageDraw.Draw(im)
d.rectangle([60, 60, W - 60, H - 60], outline=GOLD, width=3)
ctext(d, 380, 'Seçiminiz kaç numara?', f('georgiai.ttf', 70), INK)
ctext(d, 480, 'Yorumlara yazın 👇'.replace(' 👇', ''), f('georgia.ttf', 52), INK)
for k, t in enumerate(['Telefonda açılan zarf', 'İsim, tarih, fotoğraf: siz düzenlersiniz', 'Online LCV · harita · geri sayım', 'Tek ödeme 1.499 ₺']):
    ctext(d, 650 + k * 70, t, f('georgia.ttf', 40), (95, 70, 70))
ctext(d, 1020, 'Ücretsiz deneyin:', f('georgia.ttf', 42), INK)
ctext(d, 1080, 'bkestudio.com/tr', f('georgiab.ttf', 58), GOLD)
im.save(f'{OUT}/08_kapanis.jpg', quality=92)
# kontak
th = [Image.open(f'{OUT}/{n}').resize((270, 338)) for n in sorted(os.listdir(OUT)) if n.endswith('.jpg') and n[0].isdigit()]
sh = Image.new('RGB', (270 * 4, 338 * 2), 'white')
for j, t in enumerate(th): sh.paste(t, ((j % 4) * 270, (j // 4) * 338))
sh.save(os.environ.get('KONTAK', f'{OUT}/../kontak.jpg'))
