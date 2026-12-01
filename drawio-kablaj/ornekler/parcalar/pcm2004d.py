"""Xiamen Precise PCM2004D-FL-YBW-01 — 20x4 karakter LCD + PCF8574 I2C arayüz modülü."""
from ortak import INK, LIGHT, METAL, GRAY, port, stub, line, drect

PX = 2.8  # px/mm — tüm fiziksel görünüşlerde aynı ölçek
W = 460

# I2C modülü (PCF8574/PCF8574T) üzerindeki 4 pinli başlık (üstten alta, Pin 1 kenarında)
PINS = ('GND', 'VCC', 'SDA', 'SCL')
PIN_LABELS = {
    'GND': 'GND',
    'VCC': 'VCC (+5 V)',
    'SDA': 'SDA',
    'SCL': 'SCL',
}

# LCD PCB: 98,0 x 60,0 mm; 4 montaj deliği (93,0 x 55,0 mm, Ø2,5 mm)
PCB_W, PCB_H = 98.0, 60.0
HOLES = ((2.5, 2.5), (95.5, 2.5), (2.5, 57.5), (95.5, 57.5))

# I2C modülü (PCF8574T): 41,5 x 19,0 mm PCB, 16 pinli LCD başlığına (Pin 1 = x_front 10,0 mm, y = 2,5 mm) ortalı
# Ön görünüş koordinatları (X: sol=0..sağ=98, Y: üst=0..alt=60):
BP_W, BP_H = 41.5, 19.0
BP_X0 = 10.0 + 15 * 2.54 / 2 - BP_W / 2  # 8,30 mm (Pin 1'in 1,70 mm solunda)
BP_X1 = BP_X0 + BP_W                     # 49,80 mm (Pin 16'nın 1,70 mm sağında)
BP_Y0 = 0.7                              # 16 pin sırasının (y=2,5 mm) 1,80 mm üstünde
BP_Y1 = BP_Y0 + BP_H                     # 19,70 mm

# 4 pinli açılı başlık: Pin 1 kısa kenarında (X=8,30 mm), dışa doğru (~7,0 mm pin uzunluğu -> X=1,30 mm)
HDR4_TIP_X = BP_X0 - 7.0                 # 1,30 mm (98 mm LCD kenarından ~1,3 mm içeride)
HDR4_YS = (7.30, 9.84, 12.38, 14.92)     # 2,54 mm aralık: GND (üstte) .. SCL (altta)

# Yükseklik / kalınlık katmanları (mm)
T_BEZEL = 9.3    # LED arka ışık çerçeve yüksekliği (PCM2004D çizimi)
T_LPCB = 1.6     # LCD PCB kalınlığı
T_HDR = 2.54     # 16 pin başlık plastik aralayıcı (temsili)
T_BPCB = 1.6     # I2C modül PCB kalınlığı
T_TRIM = 4.9     # 3362P kontrast trimpotu yüksekliği (temsili; toplam ≈ 20,0 mm)
T_IC = 2.4       # PCF8574T SO-16 yüksekliği (temsili)
T_HDR4 = 2.54    # 4 pin açılı başlık gövde yüksekliği

# Tüm fiziksel görünüşlerde ortak port Y konumları (28 px aralık >= 20 px)
PORT_YS = (34.0, 62.0, 90.0, 118.0)


def _dashed_path(d, pts, color=INK):
    d.path(pts)
    cell = d.root[-1]
    st = cell.get('style')
    if color != INK:
        st = st.replace(INK, color)
    cell.set('style', st + 'dashed=1;dashPattern=3 2;')


def _holes(d, bx, by):
    for hx, hy in HOLES:
        cx, cy = bx + hx * PX, by + hy * PX
        d.circle(cx, cy, 4.4 * PX, METAL)
        d.circle(cx, cy, 2.5 * PX, '#ffffff')


def _pads(d, pin_xs, cy):
    for i, x in enumerate(pin_xs):
        if i == 0:
            d.rect(x - 1.0 * PX, cy - 1.0 * PX, 2.0 * PX, 2.0 * PX, METAL)
        else:
            d.circle(x, cy, 2.0 * PX, METAL)
        d.circle(x, cy, 1.0 * PX, '#ffffff')


def _fanout_side(d, tips, port_x, knee_near, knee_far, axis, dashed_mask):
    """4 pini sol (west) veya sağ (east) kenardaki eşit aralıklı portlara kesişmeden dağıtır."""
    west = axis == 'west'
    end_x = port_x + (5.0 if west else -5.0)
    for k, (key, (tx, ty)) in enumerate(zip(PINS, tips)):
        py = PORT_YS[k]
        pts = [(tx, ty), (knee_near, ty), (knee_far, py), (end_x, py)]
        if dashed_mask[k]:
            _dashed_path(d, pts)
        else:
            d.path(pts)
        port(d, key, port_x, py, axis)
        txt = PIN_LABELS[key]
        bold = key in ('GND', 'VCC')
        if west:
            d.label(port_x + 8, py - 15, 74, 13, txt, 9, 'left', bold=bold)
        else:
            d.label(port_x - 82, py - 15, 74, 13, txt, 9, 'right', bold=bold)


def on_gorunus(d):
    bx, by = 148.0, 20.0
    P = lambda x, y: (bx + x * PX, by + y * PX)

    # LCD PCB (98,0 x 60,0 mm) ve 4 montaj deliği (93,0 x 55,0 mm)
    d.rect(*P(0, 0), PCB_W * PX, PCB_H * PX, LIGHT)
    _holes(d, bx, by)

    # Metal çerçeve (87,3 x 41,7 mm) ve görünür alan V.A. (76,0 x 25,2 mm)
    bz_x, bz_y = 5.35, 9.15
    d.rect(*P(bz_x, bz_y), 87.3 * PX, 41.7 * PX, '#ffffff', extra='rounded=1;arcSize=3;')
    line(d, P(bz_x + 3.0, bz_y + 2.6), P(bz_x + 84.3, bz_y + 2.6))
    line(d, P(bz_x + 3.0, bz_y + 39.1), P(bz_x + 84.3, bz_y + 39.1))

    va_x, va_y = 9.8, 17.4
    d.rect(*P(va_x, va_y), 76.0 * PX, 25.2 * PX, LIGHT, extra='rounded=1;arcSize=4;')

    # 20x4 karakter aktif alanı (66,6 x 20,8 mm)
    aa_x, aa_y = va_x + (76.0 - 66.6) / 2, va_y + (25.2 - 20.8) / 2
    d.rect(*P(aa_x, aa_y), 66.6 * PX, 20.8 * PX, '#ffffff', stroke=GRAY)
    for r in range(1, 4):
        y = aa_y + r * 5.35 - 0.3
        d.path([P(aa_x, y), P(aa_x + 66.6, y)])
        d.root[-1].set('style', d.root[-1].get('style').replace(INK, '#cccccc'))
    for c in range(1, 20):
        x = aa_x + c * 3.35 - 0.2
        d.path([P(x, aa_y), P(x, aa_y + 20.8)])
        d.root[-1].set('style', d.root[-1].get('style').replace(INK, '#dddddd'))
    d.label(bx + va_x * PX, by + va_y * PX, 76.0 * PX, 25.2 * PX, '20×4 KARAKTER LCD', 10, bold=True, color=GRAY)

    # Sağ kenardaki dahili LED arka ışık lehim pedleri (A/K)
    ak_x = 89.2
    for yy, txt in ((23.0, 'A'), (37.0, 'K')):
        d.circle(*P(ak_x, yy), 1.4 * PX, METAL)
        d.label(bx + ak_x * PX - 8, by + (yy + (-4.2 if txt == 'A' else 1.5)) * PX, 16, 11, txt, 8, color=GRAY)
    for yy in (27.5, 32.5):
        d.circle(*P(ak_x, yy), 1.0 * PX, '#ffffff')

    # 16 pinli başlık lehim pedleri (arka taraftaki I2C modülüne lehimli)
    pin_xs = [bx + (10.0 + i * 2.54) * PX for i in range(16)]
    pad_cy = by + 2.5 * PX
    _pads(d, pin_xs, pad_cy)
    d.label(pin_xs[0] - 8, by - 13, 16, 11, '1', 8, bold=True)
    d.label(pin_xs[15] - 10, by - 13, 20, 11, '16', 8, color=GRAY)

    # Arkadaki I2C modülü izdüşümü (kesikli): PCB, 4 pin başlık, trimpot, IC, LED jumper
    drect(d, *P(BP_X0, BP_Y0), BP_W * PX, BP_H * PX)
    drect(d, *P(BP_X0, 6.03), 2.54 * PX, 10.16 * PX)       # 4 pin başlık plastik gövdesi
    drect(d, *P(14.5, 5.5), 7.0 * PX, 7.0 * PX)            # kontrast trimpotu (arkada)
    drect(d, *P(27.0, 5.8), 7.5 * PX, 10.2 * PX)           # PCF8574T entegresi (arkada)
    drect(d, *P(BP_X1, 8.0), 6.0 * PX, 5.0 * PX)           # arka ışık jumper (arkada)

    # 4 pinli başlığın uçları (arkada, sol kenara yakın X=1,30 mm) — kesikli çıkışlar
    tips = []
    for yy in HDR4_YS:
        _dashed_path(d, [P(BP_X0, yy), P(HDR4_TIP_X, yy)])
        tips.append(P(HDR4_TIP_X, yy))

    _fanout_side(d, tips, port_x=18.0, knee_near=138.0, knee_far=104.0, axis='west',
                 dashed_mask=(True, True, True, True))
    d.label(6, 195, W - 12, 16, 'Önden bakış (ekran yüzü) · kesikli: arkadaki PCF8574 I²C modülü · 98,0 × 60,0 mm',
            9, color=GRAY)


def arka_gorunus(d):
    bx, by = 37.6, 20.0
    P = lambda xr, y: (bx + xr * PX, by + y * PX)  # xr: arkadan bakışta sol=0..sağ=98

    # LCD PCB gövdesi (arkadan bakış — yatay aynalı)
    d.rect(*P(0, 0), PCB_W * PX, PCB_H * PX, LIGHT)
    _holes(d, bx, by)

    # Çerçeve arka izdüşümü (kesikli) ve büküm tırnakları
    bz_x, bz_y = 98.0 - 5.35 - 87.3, 9.15
    drect(d, *P(bz_x, bz_y), 87.3 * PX, 41.7 * PX)
    for tx in (18.0, 49.0, 80.0):
        for ty in (bz_y - 1.2, bz_y + 41.7 - 0.6):
            d.rect(*P(tx - 2.5, ty), 5.0 * PX, 1.8 * PX, METAL)

    # Temsili COB denetleyici (U1) ve sürücü alanları (U2, U3)
    for cx, cy, lbl in ((28.0, 34.5, 'U1'), (52.0, 34.5, 'U2'), (74.0, 34.5, 'U3')):
        d.circle(*P(cx, cy), 14.0 * PX, '#ffffff')
        d.label(bx + cx * PX - 14, by + cy * PX - 7, 28, 14, lbl, 9, color=GRAY)

    # Sol kenarda arka ışık A/K lehim pedleri (aynalı)
    ak_x = 98.0 - 89.2
    for yy, txt in ((23.0, 'A'), (37.0, 'K')):
        d.circle(*P(ak_x, yy), 1.4 * PX, METAL)
        d.label(bx + ak_x * PX - 8, by + (yy + (-4.2 if txt == 'A' else 1.5)) * PX, 16, 11, txt, 8, color=GRAY)

    # I2C modülü (PCF8574T) — arkada üst-sağda, Pin 16 solda / Pin 1 sağda
    bp_xr0 = PCB_W - BP_X1   # 48,20 mm
    bp_xr1 = PCB_W - BP_X0   # 89,70 mm

    # Arka ışık (LED) 2 pinli jumper — sol kısa kenardan sola uzanır
    d.rect(*P(bp_xr0 - 6.0, 8.0), 6.0 * PX, 5.0 * PX, METAL, extra='rounded=1;arcSize=15;')
    d.rect(*P(bp_xr0 - 6.0, 9.4), 1.6 * PX, 2.2 * PX, '#ffffff')
    d.label(bx + (bp_xr0 - 15.0) * PX, by + 13.8 * PX, 36, 12, 'LED j.', 8, 'right', color=GRAY)

    # I2C modül PCB gövdesi (41,5 x 19,0 mm)
    d.rect(*P(bp_xr0, BP_Y0), BP_W * PX, BP_H * PX, '#ffffff')

    # 16 pin lehim sırası (Pin 16 solda x=49,9 mm .. Pin 1 sağda x=88,0 mm, kare ped)
    pin_xs = [bx + (PCB_W - (10.0 + i * 2.54)) * PX for i in range(16)]
    pad_cy = by + 2.5 * PX
    _pads(d, pin_xs, pad_cy)
    d.label(pin_xs[15] - 10, by - 13, 20, 11, '16', 8, color=GRAY)
    d.label(pin_xs[0] - 8, by - 13, 16, 11, '1', 8, bold=True)

    # PCF8574T (SO-16) entegresi (temsili konum: modül ortasının hafif solu)
    ic_x, ic_y, ic_w, ic_h = 62.8, 5.8, 7.6, 10.2
    for k in range(8):
        ly = ic_y + 0.7 + k * 1.25
        d.rect(*P(ic_x - 1.3, ly), 1.3 * PX, 0.55 * PX, METAL)
        d.rect(*P(ic_x + ic_w, ly), 1.3 * PX, 0.55 * PX, METAL)
    d.rect(*P(ic_x, ic_y), ic_w * PX, ic_h * PX, LIGHT)
    d.circle(*P(ic_x + 1.4, ic_y + 1.4), 1.0 * PX, INK)
    d.label(bx + 61.5 * PX - 12, by + 20.6 * PX, 48, 12, 'PCF8574', 8, color=GRAY)

    # Kontrast trimpotu (3362P, ~7 x 7 mm) — IC'nin sağında
    tr_x, tr_y, tr_s = 75.5, 5.5, 7.0
    d.rect(*P(tr_x, tr_y), tr_s * PX, tr_s * PX, LIGHT)
    tcx, tcy = P(tr_x + tr_s / 2, tr_y + tr_s / 2)
    d.circle(tcx, tcy, 4.4 * PX, '#ffffff')
    line(d, (tcx - 3.2, tcy), (tcx + 3.2, tcy))
    line(d, (tcx, tcy - 3.2), (tcx, tcy + 3.2))

    # A0 / A1 / A2 adres lehim pedleri (trimpotun altında)
    for k in range(3):
        ax = 76.2 + k * 2.2
        d.rect(*P(ax, 14.3), 1.3 * PX, 1.1 * PX, METAL)
        d.rect(*P(ax, 15.9), 1.3 * PX, 1.1 * PX, METAL)
    d.label(bx + 76.0 * PX - 8, by + 20.6 * PX, 36, 12, 'A0–A2', 8, color=GRAY)

    # 4 pinli açılı başlık — sağ kısa kenarda (Pin 1 tarafı), sağa doğru uzanır
    d.rect(*P(bp_xr1 - 2.54, 6.03), 2.54 * PX, 10.16 * PX, METAL)
    tip_xr = PCB_W - HDR4_TIP_X  # 96,70 mm (LCD sağ kenarından ~1,3 mm içeride)
    tips = []
    for yy in HDR4_YS:
        d.rect(*P(bp_xr1, yy - 0.35), (tip_xr - bp_xr1) * PX, 0.70 * PX, METAL)
        tips.append(P(tip_xr, yy))

    _fanout_side(d, tips, port_x=442.0, knee_near=322.0, knee_far=356.0, axis='east',
                 dashed_mask=(False, False, False, False))
    d.label(6, 195, W - 12, 16, 'Arkadan bakış · PCF8574 I²C modülü (41,5 × 19 mm) · Pin 1 sağda · bileşen yerleşimi temsilidir',
            9, color=GRAY)


def ust_gorunus(d):
    """Üst kenardan (16 pin kenarı) profil: ekran aşağı, I2C modülü yukarı, Pin 1 solda."""
    bx = 128.0
    y_trim = 48.0
    y_bpcb = y_trim + T_TRIM * PX     # 61,72
    y_hdr = y_bpcb + T_BPCB * PX      # 66,20
    y_lpcb = y_hdr + T_HDR * PX       # 73,31
    y_bz = y_lpcb + T_LPCB * PX       # 77,79
    bz_h = T_BEZEL * PX               # 26,04 -> ekran ön yüzü y=103,83

    # Arka COB çıkıntısı (LCD PCB arkasında, kesikli, maks. 3,1 mm)
    d.rect(bx + 18.0 * PX, y_lpcb - 3.1 * PX, 62.0 * PX, 3.1 * PX, '#ffffff', stroke='#999999',
           extra='rounded=1;arcSize=25;dashed=1;dashPattern=3 2;')

    # 16 pin başlık aralayıcısı (2,54 mm) ve 16 dikey metal pin (I2C PCB <-> LCD PCB)
    d.rect(bx + (10.0 - 1.27) * PX, y_hdr, (15 * 2.54 + 2.54) * PX, T_HDR * PX, LIGHT)
    for i in range(16):
        px = bx + (10.0 + i * 2.54) * PX
        d.rect(px - 1.0, y_bpcb - 1.2, 2.0, (T_BPCB + T_HDR + T_LPCB) * PX + 2.2, METAL)

    # I2C modülü (41,5 mm genişlik): PCB, PCF8574T IC, trimpot, LED jumper, 4 pin açılı başlık
    d.rect(bx + BP_X0 * PX, y_bpcb, BP_W * PX, T_BPCB * PX, '#ffffff')
    d.rect(bx + 27.0 * PX, y_bpcb - T_IC * PX, 7.5 * PX, T_IC * PX, LIGHT)           # PCF8574T IC
    d.rect(bx + 14.5 * PX, y_trim, 7.0 * PX, T_TRIM * PX, LIGHT)                     # 3362P trimpot
    d.rect(bx + BP_X1 * PX, y_bpcb - T_HDR4 * PX, 6.0 * PX, T_HDR4 * PX, METAL)      # LED jumper

    # 4 pin açılı başlık — sol kenardan sola uzanır (GND en yakın, VCC/SDA/SCL arkasında)
    y_pin4 = y_bpcb - (T_HDR4 / 2) * PX
    d.rect(bx + BP_X0 * PX, y_bpcb - T_HDR4 * PX, 2.54 * PX, T_HDR4 * PX, METAL)
    d.rect(bx + HDR4_TIP_X * PX, y_pin4 - 1.0, (BP_X0 - HDR4_TIP_X) * PX, 2.0, METAL)

    # LCD PCB (98,0 x 1,6 mm) ve metal çerçeve (87,3 x 9,3 mm) + cam ön yüz
    d.rect(bx, y_lpcb, PCB_W * PX, T_LPCB * PX, LIGHT)
    d.rect(bx + 5.35 * PX, y_bz, 87.3 * PX, bz_h, LIGHT)
    d.rect(bx + 9.8 * PX, y_bz + bz_h - 2.2 * PX, 76.0 * PX, 2.2 * PX, '#ffffff')

    # Pin 1 göstergesi
    p1x = bx + 10.0 * PX
    d.marker(p1x, y_bz + bz_h + 7, down=False)
    d.label(p1x - 16, y_bz + bz_h + 1, 14, 12, '1', 8, 'right', bold=True)

    # 4 pin çıkışları: GND en yakın (düz), VCC/SDA/SCL arka sırada (kesikli)
    tip = (bx + HDR4_TIP_X * PX, y_pin4)
    _fanout_side(d, (tip, tip, tip, tip), port_x=18.0, knee_near=120.0, knee_far=96.0, axis='west',
                 dashed_mask=(False, True, True, True))

    # Katman ve bileşen açıklamaları (çakışmasız)
    tx = bx + 18.0 * PX
    line(d, (tx, y_trim - 1), (tx, 24))
    d.label(tx - 46, 8, 92, 14, 'Trimpot (~4,9)', 8, color=GRAY)

    jx = bx + (BP_X1 + 3.0) * PX
    line(d, (jx, y_bpcb - T_HDR4 * PX - 1), (jx, 24))
    d.label(jx - 16, 8, 120, 14, 'I²C modül · LED jumper', 8, 'left', color=GRAY)

    # 16 pin başlık etiketi COB kesikli çizgisinin üstünde (y=42)
    hx = bx + 49.5 * PX
    d.path([(hx, y_hdr + 3.5), (bx + 61.0 * PX, y_hdr + 3.5), (bx + 61.0 * PX, 45), (bx + 65.0 * PX, 45)])
    d.label(bx + 67.0 * PX, 37, 108, 14, '16 pin başlık (~2,54)', 8, 'left', color=GRAY)

    # Sağ kenarda LCD PCB / çerçeve kalınlık etiketleri
    rx = bx + PCB_W * PX
    line(d, (rx + 2, y_lpcb + 0.8 * PX), (rx + 8, y_lpcb + 0.8 * PX))
    d.label(rx + 10, y_lpcb - 6, 48, 14, 'PCB (1,6)', 8, 'left', color=GRAY)
    d.label(rx + 10, y_bz + 6, 48, 14, 'Çerçeve', 8, 'left', color=GRAY)
    d.label(rx + 10, y_bz + 17, 48, 12, '(9,3 mm)', 8, 'left', color=GRAY)

    d.label(bx + 14 * PX, y_bz + bz_h + 10, 74 * PX, 14, '▾ ön yüz (ekran) · toplam kalınlık ≈ 20 mm', 9, color=GRAY)
    d.label(6, 174, W - 12, 16, 'Üstten bakış (16 pin kenarı) · düz: en yakın (GND) · kesikli: arkadakiler', 9, color=GRAY)


def yan_gorunus(d):
    """Sol yandan (4 pin I2C başlık ucu) profil: üst=üst, ekran sağda, I2C modülü solda."""
    by = 20.0
    x_lpcb = 258.0                       # LCD PCB arka yüzü (sol kenar)
    x_bz = x_lpcb + T_LPCB * PX          # 262,48 (LCD PCB ön yüzü / çerçeve başı)
    x_hdr = x_lpcb - T_HDR * PX          # 250,89 (16 pin başlık aralayıcı)
    x_bpcb = x_hdr - T_BPCB * PX         # 246,41 (I2C PCB arka yüzü)
    x_hdr4 = x_bpcb - T_HDR4 * PX        # 239,30 (4 pin başlık gövde dışı)
    x_trim = x_bpcb - T_TRIM * PX        # 232,69 (trimpot dışı — en arka nokta)

    # LCD metal çerçeve (sağda, y=9,15..50,85 mm, 9,3 mm derinlik) ve cam ön yüz
    d.rect(x_bz, by + 9.15 * PX, T_BEZEL * PX, 41.7 * PX, LIGHT)
    d.rect(x_bz + (T_BEZEL - 2.2) * PX, by + 17.4 * PX, 2.2 * PX, 25.2 * PX, '#ffffff')

    # LCD PCB kesiti (1,6 x 60,0 mm) ve arka COB çıkıntısı (kesikli, y=24..38 mm)
    d.rect(x_lpcb, by, T_LPCB * PX, PCB_H * PX, LIGHT)
    d.rect(x_lpcb - 3.1 * PX, by + 24.0 * PX, 3.1 * PX, 14.0 * PX, '#ffffff', stroke='#999999',
           extra='rounded=1;arcSize=25;dashed=1;dashPattern=3 2;')

    # 16 pin başlık aralayıcı (y=1,23..3,77 mm) ve metal pin kesiti
    d.rect(x_hdr, by + 1.23 * PX, T_HDR * PX, 2.54 * PX, LIGHT)
    d.rect(x_bpcb - 1.2, by + 2.5 * PX - 1.1, (T_BPCB + T_HDR + T_LPCB) * PX + 2.2, 2.2, METAL)

    # I2C modül PCB kesiti (1,6 x 19,0 mm, y=0,7..19,7 mm)
    d.rect(x_bpcb, by + BP_Y0 * PX, T_BPCB * PX, BP_H * PX, '#ffffff')

    # Kontrast trimpotu (4 pin başlığın arkasında kalır ama daha yüksek: 4,9 mm)
    d.rect(x_trim, by + 5.5 * PX, T_TRIM * PX, 7.0 * PX, LIGHT)

    # 4 pin açılı başlık (en önde, uçlara doğrudan bakış: GND üstte .. SCL altta)
    d.rect(x_hdr4, by + 6.03 * PX, T_HDR4 * PX, 10.16 * PX, '#ffffff')
    pin_cx = x_hdr4 + (T_HDR4 / 2) * PX
    tips = []
    for yy in HDR4_YS:
        cy = by + yy * PX
        d.square(pin_cx, cy, 2.8)
        tips.append((pin_cx - 1.4, cy))

    _fanout_side(d, tips, port_x=18.0, knee_near=218.0, knee_far=104.0, axis='west',
                 dashed_mask=(False, False, False, False))

    # Üst yön göstergesi (LCD PCB merkezine hizalı)
    d.label(x_lpcb - 78, 2, 160, 14, '◂ I²C modülü  |  ön yüz (ekran) ▸', 8, color=GRAY)

    # Sol tarafta trimpot, I2C PCB ve COB açıklamaları (oklarla, çakışmasız)
    d.path([(x_trim + 4, by + 5.5 * PX - 1), (x_trim + 4, 21), (206, 21)])
    d.label(116, 13, 88, 14, 'Trimpot (~4,9)', 8, 'right', color=GRAY)

    d.path([(x_bpcb + 1, by + BP_Y1 * PX + 1), (x_bpcb - 5, by + BP_Y1 * PX + 6), (x_bpcb - 5, 134), (228, 134)])
    d.label(114, 127, 112, 14, 'I²C PCB (19 mm)', 8, 'right', color=GRAY)

    d.path([(x_lpcb - 3.1 * PX - 1, by + 33.0 * PX), (234, 158), (228, 158)])
    d.label(122, 151, 104, 14, 'COB (≤3,1 mm)', 8, 'right', color=GRAY)

    # Sağ tarafta LCD PCB, çerçeve ve toplam kalınlık açıklamaları (oklarla)
    rx = x_bz + T_BEZEL * PX
    line(d, (x_bz + 2, by + 4.5 * PX), (rx + 12, by + 4.5 * PX))
    d.label(rx + 14, by + 4.5 * PX - 7, 136, 14, 'LCD PCB (1,6 mm)', 8, 'left', color=GRAY)

    line(d, (rx + 1, by + 29.0 * PX), (rx + 12, by + 29.0 * PX))
    d.label(rx + 14, by + 29.0 * PX - 7, 136, 14, 'Çerçeve (9,3 mm)', 8, 'left', color=GRAY)

    d.label(rx + 14, by + 44.0 * PX, 142, 14, 'Toplam kalınlık ≈ 20 mm', 8, 'left', bold=True, color=GRAY)

    d.label(6, 195, W - 12, 16, 'Sol yandan bakış (4 pin ucu) · ön yüz sağda · GND üstte, SCL altta', 9, color=GRAY)


def sembol(d):
    bx, by, bw, bh = 120, 12, 224, 164
    d.rect(bx, by, bw, bh, LIGHT)
    d.label(bx + 4, by + 6, bw - 8, 17, 'PCM2004D + I²C', 12, bold=True)
    d.label(bx + 4, by + 24, bw - 8, 13, '20×4 karakter LCD · PCF8574 · 5 V', 9, color=GRAY)

    for k, key in enumerate(PINS):
        y = 66 + k * 24
        stub(d, bx, y, key, False)
        d.label(bx + 7, y - 7, 94, 14, PIN_LABELS[key], 9, 'left', bold=(key in ('GND', 'VCC')))

    # Sağ blokta modül özellikleri
    d.rect(bx + 108, by + 48, 106, 92, '#ffffff', stroke='#999999',
           extra='dashed=1;dashPattern=3 2;')
    d.label(bx + 112, by + 54, 98, 14, 'PCF8574 / 8574A', 8, bold=True, color=GRAY)
    d.label(bx + 112, by + 72, 98, 13, 'Adres: 0x27 / 0x3F', 8, color=GRAY)
    d.label(bx + 112, by + 88, 98, 13, 'A0–A2: adres pedi', 8, color=GRAY)
    d.label(bx + 112, by + 104, 98, 13, 'Kontrast: trimpot', 8, color=GRAY)
    d.label(bx + 112, by + 120, 98, 13, 'Arka ışık: jumper', 8, color=GRAY)

    d.label(bx + 4, by + bh - 17, bw - 8, 13, 'STN sarı-yeşil · HD44780 uyumlu · 4 pin I²C', 8, color=GRAY)


PARCA = dict(
    brand='Xiamen Precise',
    part='PCM2004D-FL-YBW-01 + I2C (PCF8574)',
    desc='20×4 karakter LCD + PCF8574 I²C arayüz modülü · 5 V · 98 × 60 × ≈20 mm · 4 pin (2,54 mm)',
    source='https://www.limpulsion.fr/upload/docs/PCM2004DFLYBS.PDF',
    source_label='LCD üretici çizimi (Xiamen Precise PCM2004D) · I²C modül kaynakları üstteki notta',
    note=(
        'LCD: PCM2004D çizimi (98×60×14 mm; Pin 1 önde x=10 mm). I²C modül: Robotronik (41,5×19×15,3 mm) ve HandsOnTec '
        'MDU-1042 (42×19 mm) kullanıldı (Components101 45×19 mm, Direnc.net uçtan uca 54×19 mm). Pin sırası (GND, VCC +5 V, '
        'SDA, SCL) Robotistan/HandsOnTec/Direnc.net/LastMinuteEngineers fotoğraflarından. IC, trimpot (~4,9 mm), jumper, A0–A2, COB ve ~2,54 mm aralık temsilidir.'
    ),
    pins=PINS,
    w=W,
    views=[
        ('Ön görünüş', 216, on_gorunus),
        ('Arka görünüş', 216, arka_gorunus),
        ('Üst görünüş', 196, ust_gorunus),
        ('Yan görünüş', 216, yan_gorunus),
        ('Bağlantı sembolü', 188, sembol),
    ],
)
