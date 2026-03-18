from PIL import Image, ImageDraw, ImageFont
import textwrap
import urllib.request
import os

FONT_PATH = "/tmp/arial.ttf"

def font_indir():
    if not os.path.exists(FONT_PATH):
        url = "https://github.com/matomo-org/travis-scripts/raw/master/fonts/Arial.ttf"
        urllib.request.urlretrieve(url, FONT_PATH)

def gorsel_olustur(baslik, ozet, dosya_adi):
    font_indir()
    
    img = Image.new("RGB", (1080, 1080), color=(20, 0, 0))
    draw = ImageDraw.Draw(img)

    # Kırmızı gradient
    for i in range(1080):
        oran = i / 1080
        r = int(180 - oran * 120)
        g = int(0)
        b = int(0)
        draw.line([(0, i), (1080, i)], fill=(r, g, b))

    # Fontlar
    font_buyuk = ImageFont.truetype(FONT_PATH, 52)
    font_orta = ImageFont.truetype(FONT_PATH, 34)
    font_kucuk = ImageFont.truetype(FONT_PATH, 28)

    # ATLAS AI etiketi
    draw.rectangle([50, 50, 320, 115], fill=(255, 255, 255))
    draw.text((70, 60), "ATLAS AI", font=font_orta, fill=(180, 0, 0))

    # Başlık
    satirlar = textwrap.wrap(baslik, width=22)
    y = 180
    for satir in satirlar[:4]:
        draw.text((60, y), satir, font=font_buyuk, fill=(255, 255, 255))
        y += 70

    # Çizgi
    draw.rectangle([60, y + 20, 1020, y + 24], fill=(255, 255, 255))

    # Özet
    ozet_satirlar = textwrap.wrap(ozet, width=42)
    y += 60
    for satir in ozet_satirlar[:7]:
        draw.text((60, y), satir, font=font_kucuk, fill=(255, 220, 220))
        y += 48

    # Alt bilgi
    draw.rectangle([0, 980, 1080, 1080], fill=(255, 255, 255))
    draw.text((60, 1000), "atlas ai  •  gündem  •  haber", font=font_kucuk, fill=(180, 0, 0))

    img.save(dosya_adi)
    print(f"✅ Görsel oluşturuldu: {dosya_adi}")
    return dosya_adi

if __name__ == "__main__":
    gorsel_olustur(
        "Test Başlığı: Bu bir deneme haberidir",
        "Bu haberin özeti burada yer alacak. Sistem test ediliyor ve görsel kalitesi kontrol ediliyor.",
        "/tmp/test_gorsel.png"
    )
