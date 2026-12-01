"""AMASS XT60E-M (XT60E1-M) — Panel tipi flanşlı erkek güç konnektörü.

Kaynaklar:
- AMASS XT60E1-M.G.* teknik dokümanı (LCSC C3040679):
  https://datasheet.lcsc.com/datasheet/pdf/64afc687316c2b3fea90e9f41a370702.pdf?productCode=C3040679
- AMASS 2023 resmi katalog s. 14 (XT60E-M.G.Y):
  https://www.china-amass.com/public/upload/20240620/94b600a6a4c042646bc89646abc8ea85.pdf
- Motorobit ürün sayfası:
  https://www.motorobit.com/xt60e-m-panel-tipi-erkek-konnektor-xt60

Tek ölçek: PX = 7.0 px/mm.
Polarite: Artı (+) düz/kare uçta, eksi (−) pahlı uçta (ortak.py XT60-M ile uyumlu).
"""
import math
from ortak import INK, LIGHT, METAL, GRAY, port, lead, stub, line, dline

PX = 7.0
CX = 158
FLANGE_L = 27.10   # mm (toplam flanş uzunluğu)
FLANGE_W = 12.10   # mm (orta kanat genişliği)
EAR_W = 8.40       # mm (vida kulakçığı genişliği)
WING_L = 16.30     # mm (geniş orta bölüm uzunluğu)
HOLE_PITCH = 20.50 # mm (montaj vida deliği aralığı)
HOLE_D = 3.00      # mm (vida deliği)
NUT_AF = 5.00      # mm (gömülü M2,5 somun anahtar ağzı; eski V1.2 çizimi)
BODY_L = 15.50     # mm (XT60 gövde uzunluğu)
BODY_W = 8.10      # mm (XT60 gövde genişliği)
CAV_L = 14.20      # mm (iç eşleşme yuvası uzunluğu)
CAV_W = 6.70       # mm (iç eşleşme yuvası genişliği)
PIN_PITCH = 7.20   # mm (pim aralığı)
PIN_D = 3.50       # mm (erkek 3,5 mm yaylı kontak çapı)
CUP_D = 4.30       # mm (arka lehim çanağı dış çapı)
FRONT_PROTR = 3.00 # mm (flanş önündeki eşleşme yakası)
FLANGE_T = 4.10    # mm (flanş kalınlığı)
REAR_BODY = 4.60   # mm (flanş arkasındaki plastik gövde)
CUP_LEN = 5.00     # mm (lehim çanağı çıkıntısı; toplam 3,0+4,1+4,6+5,0 = 16,70 mm)


def _flange_pts(cx, cy):
    """XT60E1-M kanatlı flanş dış konturu (yatay: 27,10 × 12,10 mm)."""
    hl = (FLANGE_L / 2) * PX
    hw = (FLANGE_W / 2) * PX
    ew = (EAR_W / 2) * PX
    wl = (WING_L / 2) * PX
    tl = wl + (hw - ew)  # 45° kanat geçişi
    c = 1.1 * PX         # kulak köşe pahı
    return [
        (cx - hl + c, cy - ew), (cx - tl, cy - ew), (cx - wl, cy - hw),
        (cx + wl, cy - hw), (cx + tl, cy - ew), (cx + hl - c, cy - ew),
        (cx + hl, cy - ew + c), (cx + hl, cy + ew - c), (cx + hl - c, cy + ew),
        (cx + tl, cy + ew), (cx + wl, cy + hw), (cx - wl, cy + hw),
        (cx - tl, cy + ew), (cx - hl + c, cy + ew),
        (cx - hl, cy + ew - c), (cx - hl, cy - ew + c),
    ]


def _xt60_pts(cx, cy, length, width, chamfer_right=True):
    """D-biçimli XT60 gövde veya iç yuva konturu (yatay)."""
    hl = (length / 2) * PX
    hw = (width / 2) * PX
    ch = 2.3 * PX
    if chamfer_right:
        return [
            (cx - hl, cy - hw), (cx + hl - ch, cy - hw),
            (cx + hl, cy - hw + ch), (cx + hl, cy + hw - ch),
            (cx + hl - ch, cy + hw), (cx - hl, cy + hw),
        ]
    return [
        (cx - hl + ch, cy - hw), (cx + hl, cy - hw),
        (cx + hl, cy + hw), (cx - hl + ch, cy + hw),
        (cx - hl, cy + hw - ch), (cx - hl, cy - hw + ch),
    ]


def _hex_pts(cx, cy, af_mm):
    r = (af_mm / math.sqrt(3)) * PX
    return [(cx + r * math.cos(k * math.pi / 3),
             cy + r * math.sin(k * math.pi / 3)) for k in range(6)]


def on_gorunus(d):
    """Önden bakış · eşleşme yüzü (+ sol/düz uçta, − sağ/pahlı uçta)."""
    cy = 108
    # Kanatlı flanş
    d.path(_flange_pts(CX, cy), LIGHT, True)
    # Montaj vida delikleri (20,50 mm aralık)
    for sign in (-1, 1):
        hx = CX + sign * (HOLE_PITCH / 2) * PX
        d.circle(hx, cy, (HOLE_D + 1.0) * PX, LIGHT)
        d.circle(hx, cy, HOLE_D * PX, '#ffffff')

    # XT60 dış yaka ve iç yuva (sağda pahlı − ucu, solda düz + ucu)
    d.path(_xt60_pts(CX, cy, BODY_L, BODY_W, chamfer_right=True), LIGHT, True)
    d.path(_xt60_pts(CX, cy, CAV_L, CAV_W, chamfer_right=True), '#ffffff', True)

    # Orta ayırıcı ve erkek anahtarlama tırnağı (alt iç duvarda; Motorobit ön fotoğrafıyla uyumlu)
    d.rect(CX - 0.65 * PX, cy - 1.9 * PX, 1.3 * PX, 3.8 * PX, LIGHT)
    d.rect(CX - 0.45 * PX, cy + 1.9 * PX, 0.9 * PX, 1.45 * PX, LIGHT)

    # İki adet 3,5 mm yarık-haçlı erkek kontak (+ solda, − sağda)
    for key, sign in (('+', -1), ('−', 1)):
        px = CX + sign * (PIN_PITCH / 2) * PX
        d.circle(px, cy, 4.4 * PX, LIGHT)
        d.circle(px, cy, PIN_D * PX, METAL)
        d.circle(px, cy, 2.5 * PX, METAL)
        line(d, (px - 1.15 * PX, cy), (px + 1.15 * PX, cy))
        line(d, (px, cy - 1.15 * PX), (px, cy + 1.15 * PX))
        # Gövde dışına çıkan kablo ucu ve port (kuzey)
        lead(d, key, (px, cy - (BODY_W / 2) * PX), (px, 24), 'north')
        d.label(px + 8, 17, 22, 14, key, 12, 'left', True)

    # Gövde kutup işaretleri (flanş altında)
    d.label(CX - (PIN_PITCH / 2) * PX - 12, cy + (FLANGE_W / 2) * PX + 4, 24, 15, '+', 12, bold=True)
    d.label(CX + (PIN_PITCH / 2) * PX - 12, cy + (FLANGE_W / 2) * PX + 4, 24, 15, '−', 12, bold=True)
    d.label(14, 176, 288, 14, 'Önden bakış · eşleşme yüzü (+ düz uç, − pahlı uç)', 9, color=GRAY)


def arka_gorunus(d):
    """Arkadan bakış · lehim tarafı (− sol/pahlı uçta, + sağ/düz uçta; aynalanmış)."""
    cy = 108
    # Kanatlı flanş
    d.path(_flange_pts(CX, cy), LIGHT, True)
    # Gömülü altıgen somun yuvaları (20,50 mm aralık)
    for sign in (-1, 1):
        hx = CX + sign * (HOLE_PITCH / 2) * PX
        d.path(_hex_pts(hx, cy, NUT_AF), METAL, True)
        d.circle(hx, cy, HOLE_D * PX, '#ffffff')

    # Arka XT60 gövde (solda pahlı − ucu, sağda düz + ucu)
    d.path(_xt60_pts(CX, cy, BODY_L, BODY_W, chamfer_right=False), LIGHT, True)

    # İki adet Ø4,30 mm lehim çanağı (açık ağızları dışa dönük)
    for key, sign in (('−', -1), ('+', 1)):
        px = CX + sign * (PIN_PITCH / 2) * PX
        r_out = (CUP_D / 2) * PX
        r_in = 1.35 * PX
        d.circle(px, cy, CUP_D * PX, METAL)
        d.circle(px, cy, 2.7 * PX, '#ffffff')
        # Dışa dönük açık yarım-silindir ağzı (arka plastik tabanı gösterir)
        if sign < 0:
            d.rect(px - r_out - 0.5, cy - r_in, r_out + 0.5, 2 * r_in, LIGHT, stroke='none')
            line(d, (px - r_out + 1.2, cy - r_in), (px, cy - r_in))
            line(d, (px - r_out + 1.2, cy + r_in), (px, cy + r_in))
        else:
            d.rect(px, cy - r_in, r_out + 0.5, 2 * r_in, LIGHT, stroke='none')
            line(d, (px, cy - r_in), (px + r_out - 1.2, cy - r_in))
            line(d, (px, cy + r_in), (px + r_out - 1.2, cy + r_in))
        lead(d, key, (px, cy - (BODY_W / 2) * PX), (px, 24), 'north')
        d.label(px + 8, 17, 22, 14, key, 12, 'left', True)

    d.label(CX - (PIN_PITCH / 2) * PX - 12, cy + (FLANGE_W / 2) * PX + 4, 24, 15, '−', 12, bold=True)
    d.label(CX + (PIN_PITCH / 2) * PX - 12, cy + (FLANGE_W / 2) * PX + 4, 24, 15, '+', 12, bold=True)
    d.label(14, 176, 288, 14, 'Arkadan bakış · lehim çanakları (− solda, + sağda)', 9, color=GRAY)


def ust_gorunus(d):
    """Üstten profil · eşleşme yüzü yukarıda, lehim çanakları aşağıda (− solda, + sağda)."""
    y0 = 24.0  # ön eşleşme kenarı (z = 0 mm)
    Z = lambda mm: y0 + mm * PX
    hl = (FLANGE_L / 2) * PX
    bl = (BODY_L / 2) * PX

    # Yön ipuçları
    d.label(CX - hl, 4, 86, 14, '◂ − (pahlı)', 9, 'left', color=GRAY)
    d.label(CX + hl - 86, 4, 86, 14, '+ (düz) ▸', 9, 'right', color=GRAY)

    # Ön eşleşme yakası (z = 0 .. 3,00 mm)
    d.rect(CX - bl, Z(0), BODY_L * PX, FRONT_PROTR * PX, LIGHT)
    # Sol uçtaki pah çizgisi
    line(d, (CX - bl + 2.3 * PX, Z(0)), (CX - bl + 2.3 * PX, Z(FRONT_PROTR)))

    # Montaj flanşı (z = 3,00 .. 7,10 mm)
    d.rect(CX - hl, Z(FRONT_PROTR), FLANGE_L * PX, FLANGE_T * PX, LIGHT)
    # Ön kademe çizgisi (AMASS çizimindeki ince kademe)
    line(d, (CX - hl, Z(FRONT_PROTR + 1.1)), (CX + hl, Z(FRONT_PROTR + 1.1)))
    # Vida delikleri (kesikli eksen/kanal)
    for sign in (-1, 1):
        hx = CX + sign * (HOLE_PITCH / 2) * PX
        for dx in (-1.5 * PX, 1.5 * PX):
            dline(d, hx + dx, Z(FRONT_PROTR), Z(FRONT_PROTR + FLANGE_T))
    d.label(CX - 34, Z(FRONT_PROTR + 1.2), 68, 16, 'XT60E-M', 9, bold=True)

    # Panel düzlemi işareti (flanş arka yüzü, z = 7,10 mm)
    py = Z(FRONT_PROTR + FLANGE_T)
    d.label(CX - hl - 52, py - 7, 38, 14, 'panel', 9, 'right', color=GRAY)
    line(d, (CX - hl - 12, py), (CX - hl - 2, py))

    # Arka plastik gövde (z = 7,10 .. 11,70 mm)
    z_rear = FRONT_PROTR + FLANGE_T
    z_cup0 = z_rear + REAR_BODY
    d.rect(CX - bl, Z(z_rear), BODY_L * PX, REAR_BODY * PX, LIGHT)
    line(d, (CX - bl + 2.3 * PX, Z(z_rear)), (CX - bl + 2.3 * PX, Z(z_cup0)))

    # İki adet kademeli lehim çanağı (z = 11,70 .. 16,70 mm; dışa bakan yarım-kesik)
    z_end = z_cup0 + CUP_LEN
    for key, sign in (('−', -1), ('+', 1)):
        px = CX + sign * (PIN_PITCH / 2) * PX
        cr = (CUP_D / 2) * PX
        # Tam silindir taban (2,1 mm) + içe bakan uzun dil (5,00 mm toplam)
        if sign < 0:  # sol çanak (−): dış taraf sol, uzun dil sağ (iç) yarıda
            pts = [
                (px - cr, Z(z_cup0)), (px + cr, Z(z_cup0)),
                (px + cr, Z(z_end)), (px, Z(z_end)),
                (px, Z(z_cup0 + 2.1)), (px - cr, Z(z_cup0 + 2.1)),
            ]
        else:         # sağ çanak (+): dış taraf sağ, uzun dil sol (iç) yarıda
            pts = [
                (px - cr, Z(z_cup0)), (px + cr, Z(z_cup0)),
                (px + cr, Z(z_cup0 + 2.1)), (px, Z(z_cup0 + 2.1)),
                (px, Z(z_end)), (px - cr, Z(z_end)),
            ]
        d.path(pts, METAL, True)
        lead(d, key, (px, Z(z_end)), (px, Z(z_end) + 20), 'south')
        d.label(px - 16, Z(z_end) + 27, 32, 14, key, 12, bold=True)


def sembol(d):
    """Bağlantı sembolü · 2 pin erkek güç konnektörü (ortak.py XT60-M yönüyle uyumlu)."""
    d.rect(60, 18, 196, 134, LIGHT)
    d.label(62, 24, 192, 18, 'XT60E-M', 12, bold=True)
    d.label(62, 42, 192, 14, 'Panel tipi erkek · 30 A / 500 V DC', 9, color=GRAY)
    for key, acik, y in (('+', 'düz uç', 82), ('−', 'pahlı uç', 114)):
        stub(d, 60, y, key, False)
        line(d, (60, y), (222, y))
        # Erkek pim başı sembolü
        d.rect(222, y - 3.5, 16, 7, METAL, extra='rounded=1;arcSize=50;')
        d.label(66, y - 16, 90, 14, f'{key}  ({acik})', 10, 'left', True)
    d.label(62, 134, 192, 14, 'J? · AMASS XT60-F ile eşleşir', 9, color=GRAY)


PARCA = dict(
    brand='AMASS',
    part='XT60E-M',
    desc='Panel tipi flanşlı erkek güç konnektörü · 2 pin · 7,20 mm adım · 20,50 mm vida aralığı · lehim çanaklı',
    source='https://datasheet.lcsc.com/datasheet/pdf/64afc687316c2b3fea90e9f41a370702.pdf?productCode=C3040679',
    source_label='Üretici teknik çizimi (AMASS XT60E1-M)',
    note='Artı (+) düz uçta, eksi (−) pahlı uçtadır (AMASS çizimi ve XT60-M standardı). Ölçüler Motorobit ürünündeki güncel XT60E1-M çiziminden (27,1×12,1×16,7 mm, 20,5 mm vida aralığı); eski V1.2 sürümde 20,0 mm olabilir.',
    pins=('+', '−'),
    views=[
        ('Ön görünüş', 196, on_gorunus),
        ('Arka görünüş', 196, arka_gorunus),
        ('Üst görünüş', 190, ust_gorunus),
        ('Bağlantı sembolü', 164, sembol),
    ],
)
