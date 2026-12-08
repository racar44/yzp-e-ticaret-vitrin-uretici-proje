import os
import re
import glob
import json

with open("urunler.json", "r", encoding="utf-8") as f:
    urunler = json.load(f)

# Klasördeki yedek JSON'dan app.js'in beklediği alan adlarını otomatik yakala
yedek_anahtarlar = []
yedek_dosyalar = ["urunler_yedek.json"] + glob.glob("urunler_*yedek*.json")

for yedek_dosya in yedek_dosyalar:
    if os.path.exists(yedek_dosya):
        try:
            with open(yedek_dosya, "r", encoding="utf-8") as f:
                yedek = json.load(f)
            liste = yedek if isinstance(yedek, list) else yedek.get("urunler", [])
            if liste and isinstance(liste[0], dict):
                yedek_anahtarlar = list(liste[0].keys())
                print(f"Eski JSON anahtarları ({yedek_dosya}):", yedek_anahtarlar)
                break
        except Exception:
            pass

fiyat_anahtarlari = {"fiyat", "fiyat_tl", "fiyatTL", "satis_fiyati", "price", "ucret"}
kategori_anahtarlari = {
    "kategori", "alt_kategori", "altKategori", "tur", "tip",
    "stil", "segment", "kullanim_alani", "category"
}

for anahtar in yedek_anahtarlar:
    k = anahtar.lower()
    if any(x in k for x in ["gorsel", "resim", "foto", "img", "url", "link", "stok", "numara", "beden"]):
        continue
    if any(kelime in k for kelime in ["fiyat", "price", "ucret", "tutar"]):
        fiyat_anahtarlari.add(anahtar)
    elif any(kelime in k for kelime in ["kat", "tur", "tip", "stil", "seg", "grup", "cins", "kullanim"]):
        kategori_anahtarlari.add(anahtar)

for u in urunler:
    # Bazı bot isimlerindeki "- RETIRED" yazısını da temizle
    u["ad"] = re.sub(r"\s*[-–|]?\s*RETIRED\b", "", str(u.get("ad", "")), flags=re.IGNORECASE).strip()

    fiyat_degeri = int(u.get("fiyat", 2499))
    kategori_degeri = str(u.get("kategori", "Günlük Sneaker"))

    for fa in fiyat_anahtarlari:
        u[fa] = fiyat_degeri
    for ka in kategori_anahtarlari:
        u[ka] = kategori_degeri

with open("urunler.json", "w", encoding="utf-8") as f:
    json.dump(urunler, f, ensure_ascii=False, indent=2)

print("TAMAMDIR! Tarayıcıda Ctrl + F5 yapıp kontrol et.")