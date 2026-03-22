import urllib.request
import os

def fontlari_indir():
    fontlar = {
        "/tmp/roboto_bold.ttf": "https://github.com/googlefonts/roboto/raw/main/src/hinted/Roboto-Bold.ttf",
        "/tmp/roboto.ttf": "https://github.com/googlefonts/roboto/raw/main/src/hinted/Roboto-Regular.ttf",
        "/tmp/arial.ttf": "https://github.com/matomo-org/travis-scripts/raw/master/fonts/Arial.ttf",
    }
    for dosya, url in fontlar.items():
        if not os.path.exists(dosya):
            print(f"📥 Font indiriliyor: {dosya}")
            urllib.request.urlretrieve(url, dosya)
            print(f"✅ {dosya}")

if __name__ == "__main__":
    fontlari_indir()
