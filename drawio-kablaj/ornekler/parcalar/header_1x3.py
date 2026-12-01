"""Komponentci KSTK-907 — 1x3 düz (180°) erkek pin header, 2,54 mm adım, nom. 12 mm (çizimde 11,6 mm)."""
from ortak import INK, LIGHT, METAL, GRAY, lead, stub, line

PX = 11.0  # px/mm — tüm fiziksel görünüşlerde aynı ölçek (2,54 mm = 27,94 px >= 20 px)
W = 316
CX = W / 2  # 158.0
PINS = ('1', '2', '3')

# Ölçüler: Komponentci ürün çizimi + Useconn PH-1xXXSG veri sayfası
PITCH = 2.54     # mm (adım)
BODY_L = 7.62    # mm (3 x 2,54)
BODY_W = 2.54    # mm (plastik genişliği; Useconn 2,50)
BODY_H = 2.50    # mm (plastik yüksekliği: 11,60 - 6,10 - 3,00)
PIN_TOP = 6.10   # mm (üst eşleşme pimi)
PIN_BOT = 3.00   # mm (alt PCB lehim bacağı)
PIN_SQ = 0.64    # mm (kare pim kesiti)


def _pin_xs(mirror=False):
    offs = (PITCH, 0.0, -PITCH) if mirror else (-PITCH, 0.0, PITCH)
    return [CX + o * PX for o in offs]


def _metal_pin(d, x, y_top, y_bot, w=PIN_SQ * PX):
    """Pahlı uçlu kare metal pim."""
    r = w / 2
    ch = min(2.5, (y_bot - y_top) * 0.15)
    d.path([
        (x - r + 1.2, y_top), (x + r - 1.2, y_top),
        (x + r, y_top + ch), (x + r, y_bot - ch),
        (x + r - 1.2, y_bot), (x - r + 1.2, y_bot),
        (x - r, y_bot - ch), (x - r, y_top + ch),
    ], METAL, True)


def _plastic_top(d, cy):
    """3 bölmeli kırılabilir plastik gövde (üst/alt görünüş)."""
    hw = BODY_W * PX / 2
    seg = PITCH * PX
    x0 = CX - BODY_L * PX / 2
    for i in range(3):
        sx = x0 + i * seg
        c = 2.2  # kırılma çentiği pahı
        d.path([
            (sx + c, cy - hw), (sx + seg - c, cy - hw),
            (sx + seg, cy - hw + c), (sx + seg, cy + hw - c),
            (sx + seg - c, cy + hw), (sx + c, cy + hw),
            (sx, cy + hw - c), (sx, cy - hw + c),
        ], LIGHT, True)


def ust_gorunus(d):
    cy = 96.0
    xs = _pin_xs(mirror=False)
    _plastic_top(d, cy)
    for x in xs:
        d.square(x, cy, PIN_SQ * PX)

    # Pin 1 işareti (solda)
    d.marker(xs[0], cy + BODY_W * PX / 2 + 8, down=False)

    # Gövde üstünden dışarı çıkan portlar (27,9 px aralıklı)
    py = 36.0
    for key, x in zip(PINS, xs):
        lead(d, key, (x, cy - BODY_W * PX / 2), (x, py), 'north')
        d.label(x + 3, py + 6, 20, 14, key, 10, 'left', bold=(key == '1'))

    d.label(16, 134, W - 32, 14, 'Üstten bakış (eşleşme yüzü) · Pin 1 solda', 9, color=GRAY)
    d.label(16, 148, W - 32, 14, '7,62 × 2,54 mm · 2,54 mm adım · 0,64 mm kare pim', 9, color=GRAY)


def on_gorunus(d):
    y_top = 18.0
    y_pl_top = y_top + PIN_TOP * PX          # 85.1
    y_pl_bot = y_pl_top + BODY_H * PX        # 112.6
    y_bot = y_pl_bot + PIN_BOT * PX          # 145.6
    xs = _pin_xs(mirror=False)

    # 3 metal pim (üst 6,10 mm + alt 3,00 mm)
    for x in xs:
        _metal_pin(d, x, y_top, y_pl_top)
        _metal_pin(d, x, y_pl_bot, y_bot)

    # 3 bölmeli plastik gövde (2,50 mm yükseklik + kırılma kanalları)
    seg = PITCH * PX
    x0 = CX - BODY_L * PX / 2
    for i in range(3):
        sx = x0 + i * seg
        d.rect(sx + 1.0, y_pl_top, seg - 2.0, BODY_H * PX, LIGHT)
        # Yan çıkıntı/oturma çizgisi
        d.rect(sx + 2.5, y_pl_bot - 3.5, seg - 5.0, 3.5, LIGHT)

    # PCB yüzey çizgisi (referans)
    d.path([(x0 - 16, y_pl_bot), (x0 + BODY_L * PX + 16, y_pl_bot)])
    d.root[-1].set('style', d.root[-1].get('style').replace(INK, '#aaaaaa') + 'dashed=1;dashPattern=3 3;')
    d.label(x0 + BODY_L * PX + 18, y_pl_bot - 7, 36, 14, 'PCB', 8, 'left', color=GRAY)

    # Pin 1 işareti (solda)
    d.marker(xs[0], y_top - 10, down=True)

    # Alt lehim bacaklarından aşağı çıkan portlar
    py = 178.0
    for key, x in zip(PINS, xs):
        lead(d, key, (x, y_bot), (x, py), 'south')
        d.label(x + 3, py - 21, 20, 14, key, 10, 'left', bold=(key == '1'))

    d.label(16, 208, W - 32, 14, 'Önden bakış · üst 6,10 · plastik 2,50 · alt 3,00 mm (top. 11,6)', 9, color=GRAY)


def yan_gorunus(d):
    y_top = 24.0
    y_pl_top = y_top + PIN_TOP * PX          # 91.1
    y_pl_bot = y_pl_top + BODY_H * PX        # 118.6
    y_bot = y_pl_bot + PIN_BOT * PX          # 151.6

    d.label(CX - 55, 4, 110, 14, 'Pin 1 tarafından', 9, color=GRAY)

    # Tek pim yan profili
    _metal_pin(d, CX, y_top, y_pl_top)
    _metal_pin(d, CX, y_pl_bot, y_bot)

    # Plastik gövde (2,54 mm genişlik x 2,50 mm yükseklik, alt ayaklarla)
    bw = BODY_W * PX
    bh = BODY_H * PX
    d.rect(CX - bw / 2, y_pl_top, bw, bh, LIGHT)
    d.rect(CX - bw / 2 + 4.5, y_pl_top + 2.5, bw - 9.0, bh - 7.0, '#ffffff')
    line(d, (CX - bw / 2, y_pl_bot - 4.5), (CX + bw / 2, y_pl_bot - 4.5))

    # Portlar: 1 düz (en yakın), 2 ve 3 kesikli (arkadakiler), 28 px aralıklı
    py = 184.0
    for k, (key, px) in enumerate((('1', CX - 28), ('2', CX), ('3', CX + 28))):
        lead(d, key, (CX, y_bot), (px, py), 'south', dashed=(k > 0))
        d.label(px + 3, py - 21, 20, 14, key, 10, 'left', bold=(k == 0), color=INK if k == 0 else GRAY)

    d.label(16, 212, W - 32, 14, 'Düz: en yakın uç (1) · kesikli: arkadakiler (2, 3)', 9, color=GRAY)


def alt_gorunus(d):
    # Alttan bakış (PCB lehim yüzü) — yatay aynalı: Pin 3 solda, Pin 1 sağda
    cy = 68.0
    xs = _pin_xs(mirror=True)  # [Pin 1 sağda, Pin 2 orta, Pin 3 solda]
    _plastic_top(d, cy)

    # Önerilen PCB delikleri (Ø1,02 mm) ve Pin 1 kare ped işareti
    for i, x in enumerate(xs):
        if i == 0:
            d.rect(x - 0.9 * PX, cy - 0.9 * PX, 1.8 * PX, 1.8 * PX, '#ffffff')
        else:
            d.circle(x, cy, 1.8 * PX, '#ffffff')
        d.circle(x, cy, 1.02 * PX, LIGHT)
        d.square(x, cy, PIN_SQ * PX)

    # Pin 1 işareti (sağda)
    d.marker(xs[0], cy - BODY_W * PX / 2 - 8, down=True)

    # Aşağı çıkan portlar (soldan sağa: 3, 2, 1)
    py = 114.0
    for key, x in zip(PINS, xs):
        lead(d, key, (x, cy + BODY_W * PX / 2), (x, py), 'south')
        d.label(x + 3, py - 21, 20, 14, key, 10, 'left', bold=(key == '1'))

    d.label(16, 140, W - 32, 14, 'Alttan bakış (PCB lehim yüzü) · Pin 1 sağda (kare ped)', 9, color=GRAY)
    d.label(16, 154, W - 32, 14, 'Önerilen PCB delik çapı: Ø1,02 mm · 2,54 mm adım', 9, color=GRAY)


def sembol(d):
    bx, by, bw, bh = 80, 16, 156, 134
    d.rect(bx, by, bw, bh, LIGHT)
    d.label(bx + 4, by + 6, bw - 8, 18, 'Pin Header 1×3', 11, bold=True)
    d.label(bx + 4, by + 23, bw - 8, 14, '2,54 mm · 180° düz erkek', 9, color=GRAY)

    for i, key in enumerate(PINS):
        y = 74 + i * 26
        stub(d, bx + bw, y, key, True)
        # Erkek kontak sembolü (dolu dikdörtgen + çizgi)
        d.rect(bx + 82, y - 3, 20, 6, METAL)
        line(d, (bx + 102, y), (bx + bw, y))
        d.label(bx + 16, y - 7, 58, 14, f'Pin {key}', 10, 'left', bold=(i == 0))


PARCA = dict(
    brand='Genel',
    part='1x3 pin header 2,54 mm',
    desc='Erkek pin header · 1×3 (tek sıra) · 2,54 mm adım · 180° düz · 11,6 mm (nom. 12 mm)',
    source='https://www.komponentci.net/erkek-pin-header-3-pin-12mm-254mm-1x3-180-tek-sira-pmu8359',
    source_label='Ürün sayfası ve teknik çizim',
    note=(
        'Üretici belirtilmemiş (komponentci.net stok kodu KSTK-907). Ürün başlığında 12 mm geçse de satıcı teknik çiziminde toplam pim boyu 11,6 mm '
        '(üst 6,10 + plastik 2,50 + alt 3,00 mm; Useconn PH-1xXXSG ile doğrulandı). '
        'Simetrik parça; Pin 1 ön/üst görünüşte sol uçta işaretlendi.'
    ),
    pins=PINS,
    w=W,
    views=[
        ('Üst görünüş', 168, ust_gorunus),
        ('Ön görünüş', 228, on_gorunus),
        ('Yan görünüş', 232, yan_gorunus),
        ('Alt görünüş', 172, alt_gorunus),
        ('Bağlantı sembolü', 166, sembol),
    ],
)
