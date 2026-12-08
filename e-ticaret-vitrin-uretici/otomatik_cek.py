import os
import re
import json
import time
import glob
import random
from curl_cffi import requests

HEDEF_TOPLAM = 25
ACI_SAYISI = 4
USD_KUR = 35

MAGAZALAR = [
    {"url": "https://www.allbirds.com/products.json?limit=50", "kategori": "Koşu & Spor", "max_urun": 6},
    {"url": "https://thursdayboots.com/products.json?limit=50", "kategori": "Bot & Çizme", "max_urun": 6},
    {"url": "https://vessi.com/products.json?limit=50", "kategori": "Outdoor", "max_urun": 5},
    {"url": "https://www.greats.com/products.json?limit=50", "kategori": "Günlük Sneaker", "max_urun": 5},
    {"url": "https://helmboots.com/products.json?limit=50", "kategori": "Klasik & Loafer", "max_urun": 5},
    {"url": "https://sneakerpolitics.com/products.json?limit=50", "kategori": "Günlük Sneaker", "max_urun": 6},
    {"url": "https://www.afew-store.com/products.json?limit=50", "kategori": "Koşu & Spor", "max_urun": 6},
]

YASAKLI = [
    "sock", "lace", "insole", "gift", "card", "care", "cream", "brush",
    "bag", "jacket", "tee", "shirt", "hoodie", "cap", "hat", "belt",
    "wallet", "tree", "spray", "kit", "beanie", "pant", "short", "cleaner",
    "balm", "conditioner", "protector", "polish", "gloves", "scarf", "apparel"
]

AYAKKABI_IPUCU = [
    "shoe", "boot", "sneaker", "runner", "loafer", "oxford", "derby",
    "slip", "trainer", "chelsea", "moc", "clog", "flat", "heel", "mule",
    "bootie", "chukka", "court", "strider", "dasher", "lounger", "walker",
    "weekend", "stormburst", "captain", "president", "nike", "adidas",
    "jordan", "new balance", "asics", "salomon", "puma", "vans", "converse"
]

def html_temizle(metin):
    if not metin:
        return "Günlük ve rahat kullanıma uygun kaliteli ayakkabı modeli."
    temiz = re.sub(r"<[^>]+>", " ", str(metin))
    temiz = re.sub(r"\s+", " ", temiz).strip()
    return (temiz[:170] + "...") if len(temiz) > 170 else temiz

def ayakkabi_mi(urun):
    baslik = str(urun.get("title", "")).lower()
    tip = str(urun.get("product_type", "")).lower()
    birlesik = f"{baslik} {tip}"
    if any(k in birlesik for k in YASAKLI):
        return False
    return any(k in birlesik for k in AYAKKABI_IPUCU)

def kategori_tahmin(urun, varsayilan):
    metin = f"{urun.get('title', '')} {urun.get('product_type', '')}".lower()
    if any(k in metin for k in ["boot", "chelsea", "chukka", "captain", "president"]):
        return "Bot & Çizme"
    if any(k in metin for k in ["loafer", "oxford", "derby", "dress", "brogue"]):
        return "Klasik & Loafer"
    if any(k in metin for k in ["run", "dasher", "flyer", "trail", "active"]):
        return "Koşu & Spor"
    if any(k in metin for k in ["waterproof", "storm", "outdoor", "trek", "hiking"]):
        return "Outdoor"
    return varsayilan

session = requests.Session(impersonate="chrome")
os.makedirs("images", exist_ok=True)
hazir_urunler = []

# B Planı: Eğer 'magaza_json' klasörüne Chrome'dan JSON kaydettiysen önce onları okur
yerel_jsonlar = glob.glob("magaza_json/*.json")
kaynaklar = []

if yerel_jsonlar:
    print(f"Yerel 'magaza_json' klasöründe {len(yerel_jsonlar)} dosya bulundu, oradan okunuyor...")
    for dosya in yerel_jsonlar:
        kaynaklar.append({"yerel": dosya, "kategori": "Günlük Sneaker", "max_urun": 8})
else:
    kaynaklar = MAGAZALAR

for kaynak in kaynaklar:
    if len(hazir_urunler) >= HEDEF_TOPLAM:
        break

    if "yerel" in kaynak:
        try:
            with open(kaynak["yerel"], "r", encoding="utf-8") as f:
                veriler = json.load(f).get("products", [])
        except Exception as e:
            print(f"  Dosya okunamadı ({kaynak['yerel']}): {e}")
            continue
    else:
        print(f"\nBağlanılıyor: {kaynak['url']}")
        try:
            resp = session.get(kaynak["url"], timeout=15)
            if resp.status_code != 200:
                print(f"  Atlandı (HTTP {resp.status_code})")
                time.sleep(1.5)
                continue
            veriler = resp.json().get("products", [])
            time.sleep(1.0)
        except Exception as e:
            print(f"  Hata oldu, geçiliyor: {e}")
            continue

    bu_magazadan = 0
    gorulen_modeller = set()

    for urun in veriler:
        if len(hazir_urunler) >= HEDEF_TOPLAM or bu_magazadan >= kaynak["max_urun"]:
            break
        if not ayakkabi_mi(urun):
            continue

        baslik = str(urun.get("title", "")).strip()
        model_anahtar = " ".join(baslik.lower().split()[:2])
        if model_anahtar in gorulen_modeller:
            continue

        gorsel_listesi = urun.get("images", [])
        if len(gorsel_listesi) < ACI_SAYISI:
            continue

        urun_no = len(hazir_urunler) + 1
        klasor = f"images/urun_{urun_no:02d}"
        os.makedirs(klasor, exist_ok=True)

        indirilenler = []
        for idx, img in enumerate(gorsel_listesi[:ACI_SAYISI], start=1):
            src = img.get("src", "")
            if not src:
                continue
            ayrac = "&" if "?" in src else "?"
            url_800 = f"{src}{ayrac}width=800"
            try:
                r = session.get(url_800, timeout=12)
                ct = r.headers.get("Content-Type", "").lower()
                if r.status_code == 200 and "image" in ct:
                    uzanti = "png" if "png" in ct else ("webp" if "webp" in ct else "jpg")
                    dosya_yolu = f"{klasor}/{idx}.{uzanti}"
                    with open(dosya_yolu, "wb") as f:
                        f.write(r.content)
                    indirilenler.append(dosya_yolu)
                time.sleep(0.2)
            except Exception:
                continue

        if len(indirilenler) == ACI_SAYISI:
            variants = urun.get("variants", [])
            try:
                ham_fiyat = float(variants[0].get("price", 99)) if variants else 99.0
            except Exception:
                ham_fiyat = 99.0
            fiyat_tl = int(round((ham_fiyat * USD_KUR) / 10.0) * 10) - 1
            if fiyat_tl < 999:
                fiyat_tl = random.choice([1899, 2499, 2999, 3499, 4199])

            hazir_urunler.append({
                "id": urun_no,
                "ad": baslik,
                "marka": urun.get("vendor", "StrideLab"),
                "kategori": kategori_tahmin(urun, kaynak["kategori"]),
                "fiyat": fiyat_tl,
                "stok": random.randint(5, 25),
                "numaralar": [38, 39, 40, 41, 42, 43, 44],
                "aciklama": html_temizle(urun.get("body_html", "")),
                "gorseller": indirilenler
            })
            gorulen_modeller.add(model_anahtar)
            bu_magazadan += 1
            print(f"  [{urun_no}/{HEDEF_TOPLAM}] İndirildi: {baslik} ({hazir_urunler[-1]['kategori']})")

if hazir_urunler:
    with open("urunler.json", "w", encoding="utf-8") as f:
        json.dump(hazir_urunler, f, ensure_ascii=False, indent=2)
    print(f"\nTAMAMDIR! Toplam {len(hazir_urunler)} ayakkabı ({len(hazir_urunler) * 4} görsel) hazır.")
else:
    print("\nYine 429 yediyse B Planı: Chrome'dan 4 linki Ctrl+S ile 'magaza_json' klasörüne kaydet ve tekrar çalıştır.")