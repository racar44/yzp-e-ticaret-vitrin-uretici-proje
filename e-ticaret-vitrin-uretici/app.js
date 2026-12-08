let tumUrunler = [];
let seciliKategori = "Tümü";
let aramaMetni = "";
let aktifGaleriIndex = 0;

const urunGridEl = document.getElementById("urun-grid");
const kategoriListesiEl = document.getElementById("kategori-listesi");
const aramaKutusuEl = document.getElementById("arama-kutusu");
const vitrinOzetEl = document.getElementById("vitrin-ozet");
const listeBasligiEl = document.getElementById("liste-basligi");
const sonucSayisiEl = document.getElementById("sonuc-sayisi");
const durumMesajiEl = document.getElementById("durum-mesaji");
const modalEl = document.getElementById("incele-modal");
const modalIcerikEl = document.getElementById("modal-icerik");
const modalKapatEl = document.getElementById("modal-kapat");

const VARSAYILAN_FOTO =
  "data:image/svg+xml," +
  encodeURIComponent(
    '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300"><rect width="100%" height="100%" fill="#f1f2f6"/><text x="200" y="155" text-anchor="middle" font-family="sans-serif" font-size="18" fill="#646b7a">Fotoğraf eklenmedi</text></svg>'
  );

function fiyatFormatla(tutar) {
  const sayi = Number(tutar) || 0;
  return `${sayi.toLocaleString("tr-TR")} TL`;
}

async function urunleriYukle() {
  try {
    const yanit = await fetch("./urunler.json", { cache: "no-store" });
    if (!yanit.ok) {
      throw new Error(`HTTP ${yanit.status}`);
    }
    const veri = await yanit.json();
    if (!Array.isArray(veri) || veri.length === 0) {
      throw new Error("urunler.json boş veya geçersiz.");
    }

    tumUrunler = veri;
    vitrinOzetEl.textContent = `${tumUrunler.length} Model`;
    kategorileriOlustur();
    vitrinCiz();
  } catch (hata) {
    vitrinOzetEl.textContent = "Veri Hatası";
    durumMesajiEl.classList.remove("gizli");
    durumMesajiEl.innerHTML = `
      <strong>urunler.json okunamadı.</strong><br/>
      Yerel sunucu üzerinden açtığından emin ol (<code>python -m http.server 8000</code>).<br/>
      <small>Detay: ${hata.message}</small>
    `;
  }
}

function kategorileriOlustur() {
  const kategoriler = ["Tümü", ...new Set(tumUrunler.map((u) => u.alt_kategori).filter(Boolean))];
  kategoriListesiEl.innerHTML = "";

  kategoriler.forEach((kat) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `kategori-btn ${kat === seciliKategori ? "aktif" : ""}`;
    btn.textContent = kat;
    btn.addEventListener("click", () => {
      seciliKategori = kat;
      document.querySelectorAll(".kategori-btn").forEach((b) => {
        b.classList.toggle("aktif", b.textContent === kat);
      });
      vitrinCiz();
    });
    kategoriListesiEl.appendChild(btn);
  });
}

function filtrelenmisUrunleriGetir() {
  return tumUrunler.filter((urun) => {
    const kategoriUygun = seciliKategori === "Tümü" || urun.alt_kategori === seciliKategori;
    const aranan = aramaMetni.trim().toLocaleLowerCase("tr-TR");
    if (!aranan) return kategoriUygun;

    const birlesikMetin = [
      urun.ad,
      urun.marka,
      urun.alt_kategori,
      urun.kisa_ozet,
      urun.ozellikler?.kullanim_alani,
      urun.ozellikler?.ust_yuzey,
      urun.ozellikler?.taban_yapisi,
    ]
      .filter(Boolean)
      .join(" ")
      .toLocaleLowerCase("tr-TR");

    return kategoriUygun && birlesikMetin.includes(aranan);
  });
}

function vitrinCiz() {
  const liste = filtrelenmisUrunleriGetir();
  listeBasligiEl.textContent = seciliKategori === "Tümü" ? "Tüm Modeller" : seciliKategori;
  sonucSayisiEl.textContent = `${liste.length} ürün`;

  if (liste.length === 0) {
    urunGridEl.innerHTML = "";
    durumMesajiEl.classList.remove("gizli");
    durumMesajiEl.textContent = "Arama veya kategori filtresine uygun model bulunamadı.";
    return;
  }

  durumMesajiEl.classList.add("gizli");
  urunGridEl.innerHTML = liste
    .map((urun) => {
      const anaGorsel = urun.gorseller?.[0] || VARSAYILAN_FOTO;

      return `
        <article class="urun-kart" data-id="${urun.id}">
          <div class="kart-gorsel-wrap">
            <img src="${anaGorsel}" alt="${urun.ad}" loading="lazy" onerror="this.onerror=null;this.src='${VARSAYILAN_FOTO}';" />
            <span class="kart-etiket">${urun.alt_kategori || "Ayakkabı"}</span>
          </div>
          <div class="kart-govde">
            <span class="kart-marka">${urun.marka || "Marka"}</span>
            <h4 class="kart-baslik">${urun.ad}</h4>
            <p class="kart-ozet">${urun.kisa_ozet || ""}</p>
            <div class="kart-alt">
              <span class="kart-fiyat">${fiyatFormatla(urun.fiyat_tl)}</span>
              <button type="button" class="incele-btn" data-id="${urun.id}">İncele</button>
            </div>
          </div>
        </article>
      `;
    })
    .join("");

  urunGridEl.querySelectorAll(".urun-kart").forEach((kart) => {
    kart.addEventListener("click", () => {
      inceleAc(Number(kart.dataset.id));
    });
  });
}

function inceleAc(id) {
  const urun = tumUrunler.find((u) => Number(u.id) === Number(id));
  if (!urun) return;

  aktifGaleriIndex = 0;

  const galeriKareleri = urun.gorseller?.length ? urun.gorseller : [VARSAYILAN_FOTO];

  const renklerHtml = (urun.renkler || [])
    .map((r) => `<span class="chip">${r}</span>`)
    .join("");
  const numaralarHtml = (urun.numaralar || [])
    .map((n) => `<span class="chip">${n}</span>`)
    .join("");
  const oz = urun.ozellikler || {};

  modalIcerikEl.innerHTML = `
    <div class="galeri-alan">
      <div class="ana-sahne">
        <button type="button" class="galeri-ok sol" id="galeri-geri" aria-label="Önceki fotoğraf">‹</button>
        <img id="modal-ana-foto" src="${galeriKareleri[0]}" alt="${urun.ad}" onerror="this.onerror=null;this.src='${VARSAYILAN_FOTO}';" />
        <button type="button" class="galeri-ok sag" id="galeri-ileri" aria-label="Sonraki fotoğraf">›</button>
      </div>

      <div class="thumb-serit">
        ${galeriKareleri
          .map(
            (url, idx) => `
            <button
              type="button"
              class="thumb-btn ${idx === 0 ? "aktif" : ""}"
              data-index="${idx}"
              aria-label="Fotoğraf ${idx + 1}"
            >
              <img src="${url}" alt="${urun.ad}" onerror="this.onerror=null;this.src='${VARSAYILAN_FOTO}';" />
            </button>
          `
          )
          .join("")}
      </div>
    </div>

    <div class="modal-bilgi">
      <span class="kart-marka">${urun.marka || ""} · ${urun.alt_kategori || ""}</span>
      <h3>${urun.ad}</h3>
      <div class="modal-fiyat">${fiyatFormatla(urun.fiyat_tl)}</div>
      <p class="modal-aciklama">${urun.aciklama || urun.kisa_ozet || ""}</p>

      <div class="secenek-blok">
        <h5>Renk Seçenekleri</h5>
        <div class="chip-grup">${renklerHtml || '<span class="chip">Standart</span>'}</div>
      </div>

      <div class="secenek-blok">
        <h5>Numara Seçenekleri</h5>
        <div class="chip-grup">${numaralarHtml || '<span class="chip">38 - 44</span>'}</div>
      </div>

      <div class="ozellik-tablo">
        <div class="ozellik-satir"><span>Üst Yüzey</span><span>${oz.ust_yuzey || "-"}</span></div>
        <div class="ozellik-satir"><span>Taban Yapısı</span><span>${oz.taban_yapisi || "-"}</span></div>
        <div class="ozellik-satir"><span>Kapanış</span><span>${oz.kapanis || "-"}</span></div>
        <div class="ozellik-satir"><span>Ağırlık</span><span>${oz.agirlik_gr ? `${oz.agirlik_gr} g` : "-"}</span></div>
        <div class="ozellik-satir"><span>Kullanım Alanı</span><span>${oz.kullanim_alani || "-"}</span></div>
      </div>
    </div>
  `;

  function kareSec(yeniIndex) {
    aktifGaleriIndex = (yeniIndex + galeriKareleri.length) % galeriKareleri.length;
    const anaImg = document.getElementById("modal-ana-foto");
    if (anaImg) {
      anaImg.src = galeriKareleri[aktifGaleriIndex];
    }
    modalIcerikEl.querySelectorAll(".thumb-btn").forEach((btn) => {
      btn.classList.toggle("aktif", Number(btn.dataset.index) === aktifGaleriIndex);
    });
  }

  modalIcerikEl.querySelectorAll(".thumb-btn").forEach((btn) => {
    btn.addEventListener("click", () => kareSec(Number(btn.dataset.index)));
  });

  document.getElementById("galeri-geri")?.addEventListener("click", () => kareSec(aktifGaleriIndex - 1));
  document.getElementById("galeri-ileri")?.addEventListener("click", () => kareSec(aktifGaleriIndex + 1));

  // Tek fotoğraf varsa ok ve küçük resimleri gizle
  if (galeriKareleri.length < 2) {
    modalIcerikEl.querySelectorAll(".galeri-ok, .thumb-serit").forEach((el) => el.classList.add("gizli"));
  }

  modalEl.classList.remove("gizli");
}

modalKapatEl.addEventListener("click", () => {
  modalEl.classList.add("gizli");
});

modalEl.addEventListener("click", (e) => {
  if (e.target === modalEl) {
    modalEl.classList.add("gizli");
  }
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !modalEl.classList.contains("gizli")) {
    modalEl.classList.add("gizli");
  }
});

aramaKutusuEl.addEventListener("input", (e) => {
  aramaMetni = e.target.value;
  vitrinCiz();
});

urunleriYukle();