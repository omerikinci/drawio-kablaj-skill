# drawio-kablaj · draw.io kablaj parça kütüphanesi skill'i

Bu skill, Python ile draw.io kablaj (wiring diagram) parça kütüphaneleri üretmeyi öğretir. Konnektör, anahtar, güç kaynağı, LCD ve modüller çok görünüşlü olarak çizilir: ön, arka, üst, yan ve bağlantı sembolü. Her terminal, kablonun bağlanabildiği gerçek bir draw.io portudur.

Skill şunları içerir:
- **İş akışı:** kaynak toplama, pinout ve aynalama kuralları, port kuralları.
- **Araçlar:** derleyici, statik kontrol, PNG önizleme, draw.io içinde gerçek fare sürüklemesiyle test.
- **Paralel ajan brifingi:** birden çok parçayı ajanlara bölmek için şablon.

[ELV1-revision-kablaj](https://github.com/omerikinci/ELV1-revision-kablaj) projesinden çıkarıldı. O projenin 91 şekillik kütüphanesi bu skill'in derleyicisiyle bayt bayt aynı üretiliyor.

| Örnek | |
| --- | --- |
| ![LCD + I2C](drawio-kablaj/ornekler/onizleme/05-PCM2004D-FL-YBW-01-+-I2C-PCF8574.png) | ![USB-A](drawio-kablaj/ornekler/onizleme/04-L-KLS1-181B-W.png) |
| ![AF122](drawio-kablaj/ornekler/onizleme/02-AF122.png) | ![XT60E-M](drawio-kablaj/ornekler/onizleme/03-XT60E-M.png) |

## Kurulum

Skill klasörü `drawio-kablaj/`. Kullandığın ajana göre şu klasörlerden birine kopyala ya da link ver:

| Ajan | Konum |
| --- | --- |
| Claude Code (kullanıcı) | `~/.claude/skills/drawio-kablaj/` |
| Claude Code (proje) | `<repo>/.claude/skills/drawio-kablaj/` |
| Gemini / Antigravity | `~/.gemini/config/skills/drawio-kablaj/` |
| Ortak `.agents` | `~/.agents/skills/drawio-kablaj/` ya da `<repo>/.agents/skills/drawio-kablaj/` |

```bash
git clone https://github.com/omerikinci/drawio-kablaj-skill.git
ln -s "$PWD/drawio-kablaj-skill/drawio-kablaj" ~/.claude/skills/drawio-kablaj
```

Gerekenler:
- Python 3.9+.
- Önizleme ve sürükleme testi için [draw.io masaüstü](https://www.drawio.com).
- Sürükleme testi için `pip install websocket-client`.

## Hızlı başlangıç (elle)

```bash
S=drawio-kablaj-skill/drawio-kablaj
python3 $S/scripts/derle.py --init benim-proje        # kablaj.json + parcalar/_ornek.py
cp benim-proje/parcalar/_ornek.py benim-proje/parcalar/buton.py   # düzenle
python3 $S/scripts/derle.py benim-proje               # kütüphane + katalog
python3 $S/scripts/kontrol.py benim-proje/konnektor-kutuphanesi.xml
python3 $S/scripts/onizle.py benim-proje/konnektorler.drawio benim-proje/onizleme
python3 -m venv .venv && .venv/bin/pip install websocket-client   # bir kez (Windows: .venv\Scripts\pip)
.venv/bin/python $S/scripts/qa.py benim-proje/konnektor-kutuphanesi.xml --baslat
```

Çıkan kütüphaneyi draw.io'da **Dosya → Kütüphane aç** ile aç. Şekli sayfaya sürükle, kabloyu terminal ucundaki küçük daireden çek.

## İçerik

```
drawio-kablaj/
  SKILL.md                 iş akışı (ajan bunu okur)
  references/              parça modülü biçimi, port kuralları, doğrulama, paralel ajan brifingi
  scripts/                 ortak.py, derle.py, kontrol.py, onizle.py, qa.py, cdp.py, drawio_bin.py, sablon_parca.py
  ornekler/                5 örnek parça modülü, derlenmiş kütüphane/katalog, PNG önizlemeler
```
