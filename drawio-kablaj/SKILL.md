---
name: drawio-kablaj
description: >-
  Builds draw.io wiring-diagram (kablaj şeması) part libraries with Python. It produces a
  shape library (.xml) and a multi-view catalog (.drawio) for connectors, switches, power
  supplies, LCDs and modules, where every terminal is a real draw.io port that a wire can
  attach to. Use it when the user wants to draw an electronic part or connector for
  draw.io, make a kablaj/wiring library, add a part from a datasheet or shop link, fix
  wires that cross a part's body, or check pinouts and mirroring across front, rear, top
  and side views.
---

# draw.io kablaj parça kütüphanesi

## Sonuç
Her parça bir Python modülüdür (`PARCA`). `scripts/derle.py` modülleri iki dosyaya derler:
- **Şekil kütüphanesi (.xml):** draw.io'da *Dosya → Kütüphane aç* ile açılır. Parçanın her görünüşü ayrı bir şekildir.
- **Katalog (.drawio):** Her parçaya bir sayfa. Sayfanın altında kaynak ve doğrulama notu bulunur.

Bütün terminaller **native port**'tur: gövdenin dışında görünür bir uç dairesi, tek bağlantı noktası ve tek yön. Böylece draw.io'nun dik açılı kablo yönlendiricisi kabloyu parçanın dışına çıkarır, çizimin üstünden geçirmez.

## Kurulum (bir kez)
- Python 3.9+. Derleme ve statik kontrol için ek paket gerekmez.
- [draw.io masaüstü](https://www.drawio.com) önizleme ve sürükleme testi için gerekir.
  - Standart yerde değilse yolunu `DRAWIO=<yol>` ile ver. macOS'ta `.app` paketi de olur.
  - Ekranı olmayan bir Linux sunucuda `onizle.py` ve `qa.py` komutlarını `xvfb-run -a` ile çalıştır.
- Sürükleme testi için `websocket-client` gerekir. Kendi sanal ortamına kur:
  - macOS / Linux: `python3 -m venv .venv && .venv/bin/pip install websocket-client`, çalıştırma `.venv/bin/python`.
  - Windows: `py -m venv .venv && .venv\Scripts\pip install websocket-client`, çalıştırma `.venv\Scripts\python`.

Aşağıda:
- `<skill>`: bu SKILL.md'nin bulunduğu klasör.
- `<py>`: websocket-client kurulu Python.
- `<kutuphane>` ve `<katalog>`: `kablaj.json`'daki dosya adları, uzantıları dahil.

Bütün betikler `--help` ile kullanımını gösterir. Çıkış kodları: 0 = sorun yok, 1 = hata bulundu, 2 = yanlış kullanım.

## İş akışı
1. **Proje:** `python3 <skill>/scripts/derle.py --init <proje>` komutu `kablaj.json` ve `parcalar/_ornek.py` dosyalarını oluşturur. Mevcut bir projeye ekliyorsan `kablaj.json`'daki `sira` ve `taban` alanlarına bak.
2. **Kaynak topla:**
   - Üretici teknik çizimini (PDF) bul. Pin numaraları ve adları **datasheet'teki gibi** olmalı.
   - Mağaza sayfasında çizim yoksa ya da bir ölçüden emin değilsen başka kaynaklara bak: üretici, LCSC, Mouser, DigiKey, TME, eşdeğer parçalar, ürün fotoğrafları. Kaynaklar çelişiyorsa en az ikisini karşılaştır.
   - Tahmin ettiğin her değeri `note` alanına yaz. Sessizce ölçü uydurma.
3. **Modülü yaz:** `<proje>/parcalar/<ad>.py`. Biçim ve yardımcılar için → [references/parca-modulu.md](references/parca-modulu.md). Kalite örnekleri: `ornekler/parcalar/*.py` ve `ornekler/onizleme/*.png`.
   - Tek bir px/mm ölçeği seç. Görünüşleri tek bir koordinat sisteminden türet.
   - Arka görünüş ön görünüşün **yatay aynasıdır**: `x_arka = genişlik − x_ön`.
   - Pin 1'i işaretle (kare ped, üçgen ya da nokta). Görünmeyen kısımlar kesikli çizilir.
   - Son görünüş her zaman `Bağlantı sembolü` olur ve pinleri `stub()` ile çizilir.
4. **Portlar:** Kurallar → [references/port-kurallari.md](references/port-kurallari.md). Özetle:
   - Her terminal için `lead()` ile gövdenin **dışına** bir `port()` koy.
   - Aynı kenardaki portlar aynı yöne bakar ve aralarında en az 20 px olur.
   - Sık aralıklı pinleri sırayı bozmadan açarak dağıt.
   - Pin etiketini tercihen portun gövde tarafına, hattın yanına koy.
5. **Doğrula:** Ayrıntılar → [references/dogrulama.md](references/dogrulama.md). Hata 0 olana kadar tekrarla.
   ```bash
   python3 <skill>/scripts/derle.py <proje> --sadece <ad> --cikis <tmp>      # yapısal kontroller (assert)
   python3 <skill>/scripts/onizle.py <tmp>/<katalog> <tmp>/png              # PNG'ye bak: üst üste binme, aynalama, pin sırası
   <py> <skill>/scripts/qa.py <tmp>/<kutuphane> --baslat                    # gerçek fare sürüklemesi, "hata 0" ile bitmeli
   ```
   PNG'ye mutlaka bak. Statik kontroller yanlış aynalamayı ya da yazıların üst üste binmesini yakalamaz.
6. **Yayınla:**
   - `python3 <skill>/scripts/derle.py <proje>` ile asıl dosyaları üret.
   - `python3 <skill>/scripts/kontrol.py <proje>/<kutuphane>` ile bütün kütüphaneyi kontrol et.
   - Sürükleme testini çalıştır.
   - Önizlemeleri güncelle.

## Çok parça: paralel ajanlar
Birden fazla parça varsa her ajana 1–2 parça ver.
- Ajanlar yalnız kendi `parcalar/<ad>.py` dosyalarını yazar.
- Her ajan kendi scratch klasörünü ve kendi CDP portunu kullanır.
- Hazır brifing şablonu → [references/paralel-ajanlar.md](references/paralel-ajanlar.md).

Ajan bitince sonucunu kendin kontrol et:
- PNG'leri incele.
- Pin sırasını datasheet ile karşılaştır.
- Bütün kütüphane üzerinde `kontrol.py` ve `qa.py` çalıştır.

## Sık yapılan hatalar
- **Port pin merkezinde ve gövdenin içinde:** Kablo gövdenin üstünden geçer ve geri katlanır. Port her zaman gövdenin dışında olmalı.
- **Arka ya da alt görünüşte aynalamayı unutmak:** Arkadan bakınca sağ ile sol yer değiştirir. Lehim tarafından bakış da aynıdır.
- **Mağaza adını ya da stok kodunu üretici gibi yazmak:** Üretici bilinmiyorsa bunu açıkça belirt.
- **Test sürerken draw.io CLI dışa aktarma çalıştırmak, ya da test edilen dosyayı draw.io'da açık tutmak:** Sahte hatalar çıkar ya da bağlantı kopar.
- **Parça modülünü tek başına çalıştırmak:** `from ortak import …` yalnız `derle.py` üzerinden çalışır, çünkü `scripts/` klasörünü yola derle.py ekler.
