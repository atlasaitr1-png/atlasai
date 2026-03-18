import requests
import time
import urllib.parse
from PIL import Image
import io

HF_TOKEN = os.getenv("HF_TOKEN", "")

# Her servis için durum takibi
SERVISLER = {
    "pollinations_1": {"aktif": True, "hata_kodu": []},
    "pollinations_2": {"aktif": True, "hata_kodu": []},
    "pollinations_3": {"aktif": True, "hata_kodu": []},
    "huggingface_sdxl": {"aktif": True, "hata_kodu": [402, 429]},
    "huggingface_sd2": {"aktif": True, "hata_kodu": [402, 429]},
    "huggingface_dreamshaper": {"aktif": True, "hata_kodu": [402, 429]},
    "huggingface_realistic": {"aktif": True, "hata_kodu": [402, 429]},
    "huggingface_deliberate": {"aktif": True, "hata_kodu": [402, 429]},
}

def servis_devre_disi(isim):
    SERVISLER[isim]["aktif"] = False
    print(f"  ⚠️ {isim} devre dışı!")

def gorsel_kontrol(dosya):
    try:
        img = Image.open(dosya)
        return img.size[0] >= 512
    except:
        return False

def pollinations_uret(prompt, dosya, model="flux"):
    try:
        encoded = urllib.parse.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded}?model={model}&width=1024&height=1024&nologo=true&seed={int(time.time())}"
        r = requests.get(url, timeout=120)
        if r.status_code == 429:
            return False, "limit"
        if r.status_code == 200 and len(r.content) > 10000:
            with open(dosya, "wb") as f:
                f.write(r.content)
            if gorsel_kontrol(dosya):
                return True, "ok"
    except Exception as e:
        pass
    return False, "hata"

def huggingface_uret(prompt, dosya, model_url):
    try:
        r = requests.post(
            model_url,
            headers={"Authorization": f"Bearer {HF_TOKEN}"},
            json={"inputs": prompt},
            timeout=120
        )
        if r.status_code in [402, 429]:
            return False, "limit"
        if r.status_code == 200:
            with open(dosya, "wb") as f:
                f.write(r.content)
            if gorsel_kontrol(dosya):
                return True, "ok"
    except:
        pass
    return False, "hata"

# Servis listesi - sırayla denenecek
SERVIS_LISTESI = [
    ("Pollinations Flux",      lambda p, d: pollinations_uret(p, d, "flux")),
    ("Pollinations Turbo",     lambda p, d: pollinations_uret(p, d, "turbo")),
    ("Pollinations Kontext",   lambda p, d: pollinations_uret(p, d, "kontext")),
    ("Pollinations Ghibli",    lambda p, d: pollinations_uret(p, d, "ghibli")),
    ("Pollinations Default",   lambda p, d: pollinations_uret(p, d, "flux-realism")),
    ("HF SDXL",                lambda p, d: huggingface_uret(p, d, "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0")),
    ("HF SD2",                 lambda p, d: huggingface_uret(p, d, "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-2-1")),
    ("HF Dreamshaper",         lambda p, d: huggingface_uret(p, d, "https://router.huggingface.co/hf-inference/models/Lykon/dreamshaper-8")),
    ("HF Realistic Vision",    lambda p, d: huggingface_uret(p, d, "https://router.huggingface.co/hf-inference/models/SG161222/Realistic_Vision_V6.0_B1_noVAE")),
    ("HF Deliberate",          lambda p, d: huggingface_uret(p, d, "https://router.huggingface.co/hf-inference/models/XpucT/Deliberate")),
    ("HF AbsoluteReality",     lambda p, d: huggingface_uret(p, d, "https://router.huggingface.co/hf-inference/models/Yntec/AbsoluteReality")),
    ("HF Anything",            lambda p, d: huggingface_uret(p, d, "https://router.huggingface.co/hf-inference/models/Linaqruf/anything-v3-1")),
]

# Devre dışı servisleri takip et
devre_disi = set()

def gorsel_uret(prompt, dosya):
    print(f"  🎨 Görsel üretiliyor...")
    aktif = [s for s in SERVIS_LISTESI if s[0] not in devre_disi]
    print(f"  📡 {len(aktif)}/{len(SERVIS_LISTESI)} servis aktif")

    for isim, fonksiyon in aktif:
        print(f"  → {isim} deneniyor...")
        basarili, durum = fonksiyon(prompt, dosya)
        
        if basarili:
            print(f"  ✅ {isim} başarılı!")
            return True
        elif durum == "limit":
            print(f"  🚫 {isim} limiti doldu, geçiliyor...")
            devre_disi.add(isim)
        else:
            print(f"  ↩️ {isim} başarısız, sonraki deneniyor...")
        
        time.sleep(1)

    print(f"  ❌ Tüm servisler tükendi! Yedek görsel kullanılıyor.")
    img = Image.new("RGB", (1024, 1024), (60, 0, 0))
    img.save(dosya)
    return False

if __name__ == "__main__":
    gorsel_uret("dramatic noir detective 1970s cinematic thriller", "/tmp/test_servis.png")
    import subprocess
    subprocess.run(["open", "/tmp/test_servis.png"])
