import json
import os
import time
from google import genai
from google.genai import types
from google.genai.errors import APIError

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

MODEL_ID = "gemini-3.5-flash-lite"
CIKTIS_DOSYASI = "urunler.json"
HEDEF_URUN_SAYISI = 30

# Yalnızca ayakkabı, sneaker ve bot fotoğraflarından oluşan temiz havuz
AYAKKABI_GORSELLER = [
    "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1549298916-b41d501d3772?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1560769629-975ec94e6a86?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1525966222134-fcfa99b8ae77?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1551107696-a4b0c5a0d9a2?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1600185365926-3a2ce3cdb9eb?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1460353581641-37baddab0fa2?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1515955656352-a1fa3ffcd111?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1514989940723-e8e51635b782?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1539185441755-769473a23570?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1608231387042-66d1773070a5?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1584735175315-9d5df23860e6?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1575537302964-96cd47c06b1b?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1562183241-b937e95585b6?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1512374382149-233c42b6a83b?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1520256862855-398228c41684?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1543508282-6319a3e2621f?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1605348532760-6753d2c43329?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1595341888016-a392ef8181de?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1579338559194-a162d19bf842?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1603808033192-082d6919d3e0?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1582588678413-dbf45f4823e9?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1607522370275-f14237abe5af?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1552346154-21d32810aba3?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1597045566677-8cf032ed6634?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1600185365483-26d7a4cc7519?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1587563871167-1ee9c731aefb?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?w=850&q=80",
]

YEDEK_KATALOG = [
    ("Timberland", "Timberland Premium 6-Inch Bot", "Outdoor & Bot", 7490, "Su geçirmez nubuk deri ve yastıklı bilek yapısıyla dört mevsim dayanıklı klasik bot."),
    ("Columbia", "Columbia Newton Ridge Plus Bot", "Outdoor & Bot", 6290, "Bilek destekli trekking botu; kaygan zeminlerde yüksek tutuş sağlayan kauçuk taban."),
    ("Salomon", "Salomon Quest 4 GTX Dağ Botu", "Outdoor & Bot", 8690, "Uzun doğa yürüyüşleri ve zorlu patikalar için su geçirmez membranlı yüksek bilekli bot."),
    ("Merrell", "Merrell Thermo Chill Mid Bot", "Outdoor & Bot", 5890, "Soğuk hava koşulları için ısı yalıtımlı, bilekli kışlık outdoor bot."),
    ("Lowa", "Lowa Renegade GTX Mid Bot", "Outdoor & Bot", 8990, "Dengeli taban geometrisi ve dayanıklı deri yapısıyla arazi botu."),
    ("CAT", "CAT Colorado Klasik Bot", "Outdoor & Bot", 5490, "Kalın dikişli dayanıklı yapı ve güçlü zemin tutuşu sunan ikonik şehir-outdoor botu."),
    ("Nike", "Nike Pegasus 41 Koşu Ayakkabısı", "Koşu Ayakkabısı", 5290, "Günlük koşularda tepkisel yastıklama ve nefes alabilen file üst yüzey."),
    ("Adidas", "Adidas Ultraboost Light", "Koşu Ayakkabısı", 6190, "Yüksek enerji geri dönüşü sunan orta taban ile akıcı koşu deneyimi."),
    ("ASICS", "ASICS Gel-Nimbus 26", "Koşu Ayakkabısı", 6790, "Uzun mesafe antrenmanları için yumuşak darbe emilimi ve konforlu kalıp."),
    ("Hoka", "Hoka Clifton 9", "Koşu Ayakkabısı", 5990, "Hafif gövde ve kalın yastıklamalı taban ile yumuşak adım geçişi."),
    ("New Balance", "New Balance Fresh Foam X 1080", "Koşu Ayakkabısı", 6390, "Günlük tempoda dengeli destek ve esnek taban yapısı."),
    ("Brooks", "Brooks Ghost 16", "Koşu Ayakkabısı", 5490, "Pürüzsüz geçişler ve dengeli yastıklama arayan koşucular için ideal model."),
    ("Nike", "Nike Dunk Low Retro", "Günlük Sneaker", 4490, "Sokak stiline uyumlu klasik deri panel tasarım ve rahat iç taban."),
    ("Adidas", "Adidas Samba OG", "Günlük Sneaker", 4690, "İnce profilli kauçuk taban ve zamansız günlük şehir sneaker modeli."),
    ("New Balance", "New Balance 574 Core", "Günlük Sneaker", 4290, "Süet ve file detayları birleştiren günlük kullanım odaklı klasik model."),
    ("Puma", "Puma Palermo", "Günlük Sneaker", 3890, "Retro teras esintili çizgiler ve günlük kombinlere uyumlu renk blokları."),
    ("Converse", "Converse Chuck 70 Hi", "Günlük Sneaker", 3790, "Kalın kanvas gövde ve güçlendirilmiş taban yapısıyla yüksek bilekli klasik."),
    ("Reebok", "Reebok Club C 85", "Günlük Sneaker", 3590, "Sade deri üst yüzey ve günlük şehir temposuna uygun temiz siluet."),
    ("Nike", "Nike LeBron Witness 8", "Basketbol Ayakkabısı", 4890, "Patlayıcı kalkışlar ve inişler için destekleyici taban ve bilek yapısı."),
    ("Adidas", "Adidas Dame Certified", "Basketbol Ayakkabısı", 4390, "Hızlı yön değişimleri için kavrayıcı dış taban deseni."),
    ("Under Armour", "Under Armour Curry Spawn", "Basketbol Ayakkabısı", 4590, "Sahada çeviklik ve denge sunan hafif üst yüzey."),
    ("Puma", "Puma All-Pro Nitro", "Basketbol Ayakkabısı", 4690, "Tepkisel köpük taban ile salon ve sokak oyunlarına uyumlu yapı."),
    ("Jordan", "Jordan Stay Loyal 3", "Basketbol Ayakkabısı", 4990, "Bilek ve orta ayak sabitlemesi sağlayan basketbol silueti."),
    ("New Balance", "New Balance TWO WXY v4", "Basketbol Ayakkabısı", 5190, "Çok yönlü hareketlere uyum sağlayan destekleyici taban ve saya."),
    ("Vans", "Vans Old Skool", "Yürüyüş & Kaykay", 3190, "Güçlendirilmiş burun yapısı ve waffle dış taban ile klasik kaykay/yürüyüş modeli."),
    ("Vans", "Vans Sk8-Hi", "Yürüyüş & Kaykay", 3690, "Bilek destekli kanvas-süet gövde ve yüksek zemin tutuşu."),
    ("DC", "DC Shoes Court Graffik", "Yürüyüş & Kaykay", 3290, "Dolgulu dil ve yaka yapısıyla gün boyu rahatlık sunan kaykay modeli."),
    ("Skechers", "Skechers Arch Fit Walker", "Yürüyüş & Kaykay", 3790, "Kemeri destekleyen iç taban yapısıyla uzun yürüyüşlere uygun model."),
    ("Etnies", "Etnies Jameson 2 Eco", "Yürüyüş & Kaykay", 2990, "Hafif ve esnek taban yapısıyla günlük yürüyüş ve kaykay odaklı tasarım."),
    ("Lakai", "Lakai Manchester", "Yürüyüş & Kaykay", 3390, "Dayanıklı üst yüzey ve zemin hissiyatı yüksek dış taban."),
]


def yedek_katalog_uret() -> list[dict]:
    urunler = []
    for idx, (marka, ad, kat, fiyat, ozet) in enumerate(YEDEK_KATALOG[:HEDEF_URUN_SAYISI], start=1):
        urunler.append({
            "id": idx,
            "ad": ad,
            "marka": marka,
            "alt_kategori": kat,
            "fiyat_tl": fiyat,
            "kisa_ozet": ozet,
            "aciklama": f"{ad}, {kat.lower()} kategorisinde konfor, dayanıklılık ve günlük performansı bir araya getiren özel bir modeldir.",
            "renkler": ["Siyah", "Kahverengi", "Beyaz"] if kat == "Outdoor & Bot" else ["Siyah", "Beyaz", "Gri"],
            "numaralar": [38, 39, 40, 41, 42, 43, 44],
            "ozellikler": {
                "ust_yuzey": "Su geçirmez deri / nubuk" if kat == "Outdoor & Bot" else "Nefes alabilen teknik file ve sentetik",
                "taban_yapisi": "Derin dişli kauçuk dış taban" if kat == "Outdoor & Bot" else "Yastıklamalı EVA / kauçuk taban",
                "kapanis": "Bağcıklı",
                "agirlik_gr": 490 if kat == "Outdoor & Bot" else 310,
                "kullanim_alani": kat,
            },
        })
    return urunler


def istemci_olustur() -> genai.Client | None:
    if not API_KEY:
        return None
    return genai.Client(api_key=API_KEY)


def parca_uret(client: genai.Client, baslangic_no: int, adet: int) -> list[dict]:
    prompt = f"""
Bir ayakkabı e-ticaret vitrin sitesi için Türkçe ürün verileri üret.
ID'leri {baslangic_no}'dan başlayarak {adet} adet birbirinden farklı ayakkabı modeli oluştur.
Alt kategoriler şu türlerden dengeli seçilsin: "Koşu Ayakkabısı", "Günlük Sneaker", "Basketbol Ayakkabısı", "Outdoor & Bot", "Yürüyüş & Kaykay".
ÖNEMLİ: "Outdoor & Bot" kategorisine mutlaka bilekli kışlık bot, trekking bot veya su geçirmez dağ botu modelleri yaz.

Çıktıyı SADECE geçerli bir JSON dizisi (list) olarak ver; markdown (```json) kullanma.
Her nesnede şu alanlar bulunsun:
- "id": tamsayı
- "ad": string (marka + model adı)
- "marka": string
- "alt_kategori": string
- "fiyat_tl": sayı
- "kisa_ozet": string (1-2 cümle)
- "aciklama": string
- "renkler": string listesi
- "numaralar": sayı listesi
- "ozellikler": {{
    "ust_yuzey": string,
    "taban_yapisi": string,
    "kapanis": string,
    "agirlik_gr": sayı,
    "kullanim_alani": string
  }}
"""
    son_hata = None
    for deneme in range(1, 4):
        try:
            response = client.models.generate_content(
                model=MODEL_ID,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.75,
                    response_mime_type="application/json",
                ),
            )
            ham_metin = (response.text or "").strip()
            if ham_metin.startswith("```"):
                ham_metin = ham_metin.strip("`").replace("json", "", 1).strip()
            veri = json.loads(ham_metin)
            if not isinstance(veri, list) or len(veri) == 0:
                raise ValueError("Model geçerli JSON listesi döndürmedi.")
            return veri
        except (APIError, json.JSONDecodeError, ValueError) as hata:
            son_hata = hata
            print(f"Uyarı (deneme {deneme}/3): {hata}")
            time.sleep(2)

    raise RuntimeError(f"API üretimi tamamlanamadı: {son_hata}")


def gorselleri_bagla(urunler: list[dict]) -> list[dict]:
    n = len(AYAKKABI_GORSELLER)
    temiz_liste = []
    for idx, urun in enumerate(urunler):
        urun["id"] = int(urun.get("id", idx + 1))
        ana = AYAKKABI_GORSELLER[idx % n]
        # Her ürün kendi ana görseliyle başlasın; galeri kutuları da o ürünün görseli olsun
        urun["gorseller"] = {
            "yan_gorunum": ana,
            "on_gorunum": ana,
            "ust_gorunum": ana,
            "detay_taban": ana,
        }
        temiz_liste.append(urun)
    return temiz_liste


def main() -> None:
    client = istemci_olustur()
    tum_urunler: list[dict] = []

    try:
        if client is None:
            raise RuntimeError("API anahtarı bulunamadı.")
        for parca_index, (baslangic, adet) in enumerate([(1, 15), (16, 15)], start=1):
            print(f"{parca_index}. parça üretiliyor ({baslangic} - {baslangic + adet - 1})...")
            parca = parca_uret(client, baslangic, adet)
            tum_urunler.extend(parca)
            time.sleep(1)
        tum_urunler = tum_urunler[:HEDEF_URUN_SAYISI]
    except Exception as err:
        print(f"API yanıt veremedi ({err}). Hazır 30 ürünlük katalog kullanılıyor...")
        tum_urunler = yedek_katalog_uret()

    tum_urunler = gorselleri_bagla(tum_urunler)

    with open(CIKTIS_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(tum_urunler, f, ensure_ascii=False, indent=2)

    print(f"Tamamlandı! {len(tum_urunler)} adet ürün '{CIKTIS_DOSYASI}' dosyasına kaydedildi.")


if __name__ == "__main__":
    main()