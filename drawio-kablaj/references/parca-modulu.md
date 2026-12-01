# Parça modülü

`<proje>/parcalar/<ad>.py`. Adı `_` ile başlayan dosyalar (şablonlar) tam derlemeye girmez.

```python
from ortak import INK, LIGHT, METAL, GRAY, port, lead, stub, line, dline, drect, dot

PX = 6.0            # px/mm — bütün fiziksel görünüşlerde aynı
CX = 158            # grup merkez x (w=316 için)

def on(d):          # Drawing nesnesine (0,0)-(w,h) içinde çiz
    ...
def sembol(d):
    ...

PARCA = dict(
    brand='KLS', part='L-KLS1-181B-W',
    desc='USB 2.0 Tip-A dişi · dikey THT',                  # sayfa alt başlığı
    source='https://…pdf', source_label='Üretici teknik çizimi',
    note='Pin sırası … çiziminden. … temsilidir; ölçerek doğrula.',  # en çok ~2 satır
    pins=('1 VBUS', '2 D−', '3 D+', '4 GND', 'SH1', 'SH2'),
    views=[('Üst görünüş', 230, ust), ('Ön görünüş', 230, on),
           ('Alt görünüş', 200, alt), ('Bağlantı sembolü', 190, sembol)],
    w=316,                                                  # 100..460
)
```

- `views` öğesi: `(ad, yükseklik, fonksiyon[, bu görünüşün pinleri])`. Bir görünüşte farklı terminal kümesi varsa dördüncü alanı kullan (ör. IEC soketin ön yüzünde L/PE/N, arka yüzünde N/PE/F).
- Yükseklik sınırı görünüş sayısına göre değişir: 1–4 görünüş ≤ 310 px, 5–6 görünüş ≤ 236 px, 7–8 görünüş ≤ 170 px. `derle.py` bunu assert ile kontrol eder.
- Görünüş adları (Türkçe kütüphane için): `Üst görünüş`, `Ön görünüş`, `Yan görünüş`, `Arka görünüş`, `Alt görünüş`, `Bağlantı sembolü`. Her görünüşün altına bakış yönünü yazan küçük gri bir açıklama koy, ör. "Arkadan bakış (lehim tarafı) · Pin 1 sağda".

## Drawing API (`ortak.Drawing`)
| Metot | Not |
| --- | --- |
| `cell(x, y, w, h, style, value='', port=None, tooltip=None)` | Ham hücre. `port=` verilirse terminal nesnesi olur; bunun yerine `port()` kullan. |
| `rect(x, y, w, h, fill='#ffffff', stroke=INK, extra='')` | `extra`: ek stil, ör. `'rounded=1;arcSize=10;'` ya da `'dashed=1;dashPattern=3 2;'` |
| `circle(x, y, çap, fill='#ffffff', stroke=INK, dashed=False, extra='')` | Merkezden çizer. Gizli dairesel parçalar için `dashed=True`. |
| `label(x, y, w, h, metin, size=11, align='center', bold=False, color=INK, link=None)` | `align`: `left`, `center`, `right`. `link` verilirse tıklanabilir. |
| `path([(x, y), …], fill='none', closed=False, dashed=False, stroke=INK, extra='')` | Çoklu çizgi ya da çokgen (stencil). Kesikli ya da gri yardımcı çizgiler için `dashed` ve `stroke`. |
| `marker(x, y, down=True)` | Pin 1 üçgeni; ucu (x, y) noktasından aşağı (`down=False` → yukarı) bakar. |
| `socket(x, y, size=12)` · `square(x, y, size=6)` | Dişi yuva (iç içe kare), metal kare ped. Merkezden çizilir. |

## Yardımcılar (`ortak`)
| Fonksiyon | Ne yapar |
| --- | --- |
| `port(d, ad, x, y, eksen, size=10)` | Uç dairesi (çapı `size`), merkezi (x, y). `eksen`: `west`, `east`, `north`, `south` (kablonun çıkış yönü). |
| `lead(d, ad, pin_xy, port_xy, eksen, dashed=False, size=10)` | Pinden porta L biçimli hat çizer ve portu koyar. Arkada kalan pinler için `dashed=True`. |
| `stub(d, x, y, ad, east)` | Sembol bacağı. `east=True` → sağa çıkar, bağlantı noktası dış uçta. |
| `pinrow(d, [(x, ad)], y, label_above=True, size=10)` | Alt kenarda (`south`) etiketli düz port sırası; etiket varsayılan olarak portun üstünde, gövde tarafında. **Burada `size` etiketin yazı boyudur** (port çapı her zaman 10). |
| `line(d, a, b)` | Düz çizgi, a ve b `(x, y)` noktaları. |
| `dline(d, x, y1, y2)` | Kesikli dikey çizgi (gizli kenar, eksen). |
| `drect(d, x, y, w, h)` | Kesikli dikdörtgen (arkada kalan gövde ya da modül). |
| `tab(d, x, y, w=12, h=32, hole=True)` | Faston bıçağı; (x, y) üst orta noktası, aşağı uzanır. |
| `screw(d, x, y, çap)` | Vida başı (çarpı işaretli metal daire). |
| `earth(d, x, y)` | Toprak işareti; (x, y) üst ucu. |
| `fuse(d, x, y, w=36, h=12)` | Sigorta sembolü; (x, y) sol orta noktası. |
| `dot(d, x, y, r=3.5)` | Dolu nokta (bağlantı noktası, pin 1 işareti). |

Renkler: `INK` çizgi, `LIGHT` plastik gövde, `METAL` metal kontak, `GRAY` ikincil yazı, beyaz.

## Görünüş kuralları
- **Ön / üst (eşleşme yüzü):** Kullanıcının panelden ya da parçanın karşısından gördüğü yüz.
- **Arka / alt (lehim tarafı):** Ön görünüşün yatay aynası, `x_arka = W − x_ön`. Pin 1 karşı tarafa geçer.
- **Yan / kenar profili:** Görüş doğrultusunda üst üste binen pinlerden en yakındakinin hattı düz, arkadakilerin hattı kesikli çizilir. Bütün pinler ayrı portlara açılır.
- **Üst üste monteli modüller** (LCD + I2C kartı gibi): Ön görünüşte arkada kalan kart kesikli, arka görünüşte ayrıntılı çizilir. Kenar profilinde katmanlar (çerçeve, ana kart, başlık, modül kartı) kalınlıklarıyla gösterilir. Terminaller yalnız dışarı açılan konnektörün pinleridir.
- **Sembol:** Pin adları datasheet'teki gibi yazılır; besleme gibi ek bilgi parantez içinde verilir, ör. `VCC (+5 V)`. Anahtarlarda kontak yapısı (ortak uç, konumlar) blok içinde çizilir.
