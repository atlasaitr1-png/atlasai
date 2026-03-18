import requests
from PIL import Image, ImageDraw, ImageFont
import textwrap
import os

FONT_BOLD = "/tmp/roboto_bold.ttf"
FONT_REG = "/tmp/roboto.ttf"
PEXELS_KEY = os.getenv("PEXELS_KEY")

BILGILER = [
    {"bilgi": "Lalochezia hastalığı: Bu hastalığın başlıca belirtisi, insanın küfür ederek huzur bulmasıdır.", "arama": "angry man driving car"},
    {"bilgi": "Bal hiç bozulmaz. 3000 yıllık Mısır mumyalarında bulunan bal hâlâ yenebilir durumdaydı.", "arama": "honey jar golden"},
    {"bilgi": "Oxford Üniversitesi, Aztec İmparatorluğu'ndan 150 yıl daha eskidir.", "arama": "oxford university"},
    {"bilgi": "Bir ahtapotun 3 kalbi vardır. İkisi solungaçlara, biri vücudun geri kalanına kan pompalar.", "arama": "octopus underwater"},
    {"bilgi": "İnsanlar uyurken horladıklarını duyamaz. Çünkü horlarken zaten uykudadırlar.", "arama": "person sleeping funny"},
]

def pexels_gorsel_indir(arama, dosya):
    headers = {"Authorization": PEXELS_KEY}
    r = requests.get(f"https://api.pexels.com/v1/search?query={arama}&per_page=1&orientation=square", headers=headers)
    if r.status_code == 200:
        data = r.json()
        if data["photos"]:
            img_url = data["photos"][0]["src"]["large"]
            img_data = requests.get(img_url).content
            with open(dosya, "wb") as f:
                f.write(img_data)
            return True
    return False

def gorsel_olustur(bilgi, arama, cikti_dosya):
    W, H = 1080, 1080

    img = Image.new("RGB", (W, H), (180, 0, 0))
    draw = ImageDraw.Draw(img)

    # Kırmızı gradient arka plan
    for i in range(H):
        oran = i / H
        r = int(200 - oran * 80)
        draw.line([(0, i), (W, i)], fill=(r, 0, 0))

    # Fontlar
    font_logo_buyuk = ImageFont.truetype(FONT_BOLD, 72)
    font_logo_kucuk = ImageFont.truetype(FONT_BOLD, 52)
    font_bilgi = ImageFont.truetype(FONT_BOLD, 42)
    font_alt = ImageFont.truetype(FONT_REG, 26)

    # ---- BAŞLIK: SON DAKİKA STİLİ ----
    # Siyah bant
    draw.rectangle([0, 0, W, 220], fill=(10, 10, 10))
    # Kırmızı çizgi
    draw.rectangle([0, 215, W, 225], fill=(220, 0, 0))

    # "İLGİNÇ" yazısı - beyaz
    draw.text((W//2, 40), "İLGİNÇ", font=font_logo_buyuk, fill=(255, 255, 255), anchor="mt")

    # "BİLGİLER" yazısı - sarı kutu içinde
    bilgiler_w = 420
    bilgiler_x = (W - bilgiler_w) // 2
    draw.rectangle([bilgiler_x, 115, bilgiler_x + bilgiler_w, 200], fill=(255, 200, 0))
    draw.text((W//2, 120), "BİLGİLER", font=font_logo_kucuk, fill=(10, 10, 10), anchor="mt")

    # ---- BİLGİ METNİ ----
    satirlar = textwrap.wrap(bilgi, width=26)
    y = 260
    for satir in satirlar:
        draw.text((W//2, y), satir, font=font_bilgi, fill=(255, 255, 255), anchor="mt")
        y += 62

    # ---- FOTOĞRAF ----
    gorsel_dosya = "/tmp/pexels_gorsel.jpg"
    if pexels_gorsel_indir(arama, gorsel_dosya):
        foto = Image.open(gorsel_dosya).convert("RGB").resize((W, 420))
        # Foto üstüne kırmızı yarı saydam overlay
        overlay = Image.new("RGBA", (W, 420), (180, 0, 0, 80))
        foto_rgba = foto.convert("RGBA")
        foto_rgba = Image.alpha_composite(foto_rgba, overlay)
        img.paste(foto_rgba.convert("RGB"), (0, 640))

    # Alt çizgi
    draw.rectangle([0, 1040, W, 1080], fill=(10, 10, 10))
    draw.text((W//2, 1048), "ilginçbilgiler.tr  •  Her gün yeni bir bilgi", font=font_alt, fill=(180, 180, 180), anchor="mt")

    img.save(cikti_dosya)
    print(f"✅ Görsel hazır: {cikti_dosya}")
    return cikti_dosya

gorsel_olustur(BILGILER[0]["bilgi"], BILGILER[0]["arama"], "/tmp/bilgi_test.png")

import subprocess
subprocess.run(["open", "/tmp/bilgi_test.png"])
