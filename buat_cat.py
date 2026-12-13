"""Cat dasar badan A320: putih, jendela kabin, dan garis pintu.

    python scripts/fbw3d/buat_cat.py A320-family-dev/Models scripts/fbw3d/livery-a320.png

Berkas hasilnya boleh dilukis (livery), lalu export_model.py memakainya apa adanya.
Berkas yang sudah ada tidak ditimpa, supaya lukisannya tidak hilang.
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw

models, out = sys.argv[1:3]
if os.path.exists(out):
    raise SystemExit('sudah ada, tidak ditimpa: ' + out)

asli = Image.open(os.path.join(models, 'Fuselage', 'res', 'Fuse-Main.png')).convert('RGB')
PUTIH, KACA, GARIS = (244, 247, 252), (36, 52, 92), (170, 182, 208)
S = 2  # digambar pada 4096 lalu diperkecil, supaya tepinya halus
cat = Image.new('RGB', asli.size, PUTIH)
kuas = ImageDraw.Draw(cat)

# jendela kabin: cari posisinya di dua pita tekstur asli (kiri dan kanan badan)
for atas, bawah in ((370, 425), (1345, 1405)):
    r, g, b = asli.crop((540, atas, 3040, bawah)).split()
    terang = ImageChops.lighter(ImageChops.lighter(r, g), b)
    gelap = ImageChops.darker(ImageChops.darker(r, g), b)
    netral = ImageChops.subtract(terang, gelap).point(lambda v: 255 if v < 25 else 0)
    jendela = ImageChops.multiply(netral, terang.point(lambda v: 255 if v < 150 else 0))
    lebar, tinggi = jendela.size
    isi = [sum(1 for y in range(tinggi) if jendela.getpixel((x, y))) for x in range(lebar)]
    x = 0
    while x < lebar:
        if isi[x] < 8:
            x += 1
            continue
        awal = x
        while x < lebar and isi[x] >= 8:
            x += 1
        if 14 <= x - awal <= 40:
            kotak = jendela.crop((awal, 0, x, tinggi)).getbbox()
            cx = 540 + (awal + x) / 2
            cy = atas + (kotak[1] + kotak[3]) / 2
            kuas.rounded_rectangle((cx - 12, cy - 17, cx + 12, cy + 17), radius=11, fill=KACA)

# garis pintu (koordinat piksel pada tekstur 4096)
for kiri, atas, kanan, bawah in (
        (505, 271, 621, 496), (3163, 267, 3267, 498), (1550, 352, 1596, 456), (1643, 352, 1690, 456),
        (505, 1255, 621, 1497), (3163, 1257, 3267, 1505), (1550, 1314, 1596, 1420), (1643, 1314, 1690, 1420)):
    kuas.rounded_rectangle((kiri, atas, kanan, bawah), radius=18, outline=GARIS, width=5)

cat.resize((asli.width // S, asli.height // S), Image.LANCZOS).save(out, optimize=True)
print('ditulis:', out)
