"""KLS Electronic L-KLS1-181B-W — USB 2.0 Tip-A dişi, dikey (180°) THT konnektör.

Ölçüler ve pin düzeni kaynakları:
- Üretici teknik çizimi (KLS, Rev V0 2026-05-09, sayfa 3 L-KLS1-181B-x; sayfa 1 L-KLS1-1823-X pin 1–4):
  https://img.klsele.com/admin/product_upload/20260914084106KLS1-181B%20%20KLS1-1823%20%20KLS1-1831.pdf
- Eski KLS revizyonu (2018-03-01, çapraz kontrol):
  https://cdn.promelec.ru/upload/items/2022/10/27/KLS1-18xx-W_.pdf
- USB 2.0 Tip-A dikey dişi pin numaralandırma doğrulaması (Same Sky UJ2-AV-TH):
  https://www.sameskydevices.com/product/resource/uj2-av-th.pdf
"""
from ortak import INK, LIGHT, METAL, GRAY, port, lead, stub, line, dline, drect, earth

PX = 8.0   # px/mm — tüm fiziksel görünüşlerde aynı ölçek
W = 336
CX = W / 2  # 168.0

PINS = ('1 VBUS', '2 D−', '3 D+', '4 GND', 'SH1', 'SH2')

# KLS 2026 çizimi temel ölçüler (mm)
SHELL_W = 13.10       # ana metal gövde genişliği (2018: 13,20)
MOUTH_W = 14.25       # ağız flanşı genişliği (2018: 14,20)
SHIELD_OUT_W = 15.50  # bükülü şasi bacakları dış genişliği (2018: 15,65)
SHELL_D = 5.70        # ana gövde kalınlığı (2018: 5,70 ± 0,10)
MOUTH_D = 7.00        # ağız flanşı kalınlığı (2018: 6,70)
BODY_H = 13.70        # PCB üstü gövde yüksekliği (2018: 13,80)
PIN_L = 3.00          # sinyal pini uzunluğu (16,70 - 13,70)
SH_L = 3.80           # şasi bacağı uzunluğu (17,50 - 13,70; 2018: 4,20)
PIN_XS = (-3.50, -1.00, 1.00, 3.50)  # 2,50 – 2,00 – 2,50 mm (toplam 7,00 mm)
SH_X = 6.57           # şasi deliği merkezleri ±6,57 mm (13,14 mm; 2018: 13,00 mm)
SH_OFF = 2.40         # sinyal pin sırası – şasi bacağı eksen kayması (2018: 2,50 mm)

SRC = 'https://img.klsele.com/admin/product_upload/20260914084106KLS1-181B%20%20KLS1-1823%20%20KLS1-1831.pdf'


def _fan_lead(d, key, ax, ay, bx, by, y_bend, axis, dashed=False):
    """Pin ucundan gövde dışına çakışmasız dik kırımlı bağlantı hattı + port."""
    pts = [(ax, ay), (ax, y_bend), (bx, y_bend)]
    d.path(pts)
    if dashed:
        cell = d.root[-1]
        cell.set('style', cell.get('style') + 'dashed=1;dashPattern=3 2;')
    lead(d, key, (bx, y_bend), (bx, by), axis, dashed=dashed)


def ust(d):
    """Üst görünüş: eşleşme yüzü (bileşen tarafından aşağı bakış), plastik dil üstte."""
    cy = 114.0
    mw, md = MOUTH_W * PX, MOUTH_D * PX
    sw, sd = SHELL_W * PX, SHELL_D * PX

    # Şasi yan kulakları (dıştan dışa 15,50 mm)
    y_sh = cy + (SH_OFF / 2) * PX
    ear_w = (SHIELD_OUT_W - MOUTH_W) * PX / 2
    d.rect(CX - SHIELD_OUT_W * PX / 2, y_sh - 5, ear_w + 4, 10, METAL)
    d.rect(CX + MOUTH_W * PX / 2 - 4, y_sh - 5, ear_w + 4, 10, METAL)

    # Ağız flanşı ve ana metal kılıf
    d.rect(CX - mw / 2, cy - md / 2, mw, md, LIGHT, extra='rounded=1;arcSize=8;')
    d.rect(CX - sw / 2, cy - sd / 2, sw, sd, '#ffffff')

    # İç metal kılıf duvarı (ince çerçeve)
    d.rect(CX - sw / 2 + 3, cy - sd / 2 + 3, sw - 6, sd - 6, '#ffffff')

    # Beyaz plastik dil (üst yarıda) ve alt yüzündeki 4 kontak yayı
    tongue_w = 11.10 * PX
    tongue_h = 1.90 * PX
    tongue_y = cy - sd / 2 + 5
    d.rect(CX - tongue_w / 2, tongue_y, tongue_w, tongue_h, LIGHT)

    # Alt kenardaki iki tutma yayı çıkıntısı (boşluk tarafı)
    for sx in (-3.2, 3.2):
        d.rect(CX + sx * PX - 6, cy + sd / 2 - 7, 12, 4, METAL)
    # Üst kenardaki iki küçük yay yuvası
    for sx in (-3.2, 3.2):
        d.rect(CX + sx * PX - 5, cy - sd / 2 + 2, 10, 3, LIGHT)

    # 4 USB kontağı (soldan sağa: 1 VBUS, 2 D−, 3 D+, 4 GND)
    contact_y = tongue_y + tongue_h - 4
    pin_order = ('1 VBUS', '2 D−', '3 D+', '4 GND')
    port_xs = (CX - 87, CX - 29, CX + 29, CX + 87)
    bends = (74, 63, 63, 74)
    y_port = 40
    for key, mm_x, px, yb in zip(pin_order, PIN_XS, port_xs, bends):
        ax = CX + mm_x * PX
        d.rect(ax - 3.5, contact_y - 2, 7, 6, METAL)
        _fan_lead(d, key, ax, contact_y - 2, px, y_port, yb, 'north')
        d.label(px - 26, 13, 52, 14, key, 9, bold=(key == '1 VBUS'))

    # Pin 1 işareti
    d.marker(CX + PIN_XS[0] * PX, cy + md / 2 + 9, down=False)
    d.label(CX + PIN_XS[0] * PX - 12, cy + md / 2 + 12, 24, 12, '1', 9, bold=True)

    # Şasi bağlantıları (SH1 solda, SH2 sağda)
    lead(d, 'SH1', (CX - SHIELD_OUT_W * PX / 2, y_sh), (CX - 102, y_sh), 'west')
    d.label(CX - 114, y_sh + 8, 30, 13, 'SH1', 9)
    lead(d, 'SH2', (CX + SHIELD_OUT_W * PX / 2, y_sh), (CX + 102, y_sh), 'east')
    d.label(CX + 84, y_sh + 8, 30, 13, 'SH2', 9)

    d.label(8, 174, W - 16, 14, 'Üstten bakış (eşleşme yüzü / bileşen tarafı) · dil üstte', 9, color=GRAY)


def on(d):
    """Ön görünüş: geniş yüz (yuva boşluğu tarafından bakış), ağız yukarıda, 1 solda."""
    y_top = 18.0
    y_pcb = y_top + BODY_H * PX
    sw = SHELL_W * PX
    mw = MOUTH_W * PX

    # Metal gövde ve ağız flanşı
    d.rect(CX - mw / 2, y_top, mw, 5, LIGHT)
    d.rect(CX - sw / 2, y_top + 5, sw, BODY_H * PX - 5, LIGHT)

    # Orta kenet dikişi (boşluk yüzü metal birleşim yeri)
    line(d, (CX, y_top + 5), (CX, y_top + 42))
    d.path([(CX, y_top + 42), (CX + 5, y_top + 42), (CX + 5, y_top + 54),
            (CX - 5, y_top + 54), (CX - 5, y_top + 66), (CX, y_top + 66)])
    line(d, (CX, y_top + 66), (CX, y_pcb))

    # İki yaylı tutma dili (metal gövdede basılı)
    for sx in (-3.2, 3.2):
        bx = CX + sx * PX
        d.path([(bx - 10, y_top + 62), (bx - 7, y_top + 20),
                (bx + 7, y_top + 20), (bx + 10, y_top + 62)], '#ffffff', False)
        d.rect(bx - 5, y_top + 25, 10, 7, LIGHT)

    # PCB oturma düzlemi referans çizgisi (hafif kesikli)
    for seg in ((CX - 76, CX - 60), (CX + 60, CX + 76)):
        d.path([(seg[0], y_pcb), (seg[1], y_pcb)])
        d.root[-1].set('style', d.root[-1].get('style') + 'dashed=1;dashPattern=3 2;strokeColor=' + GRAY + ';')

    # İki kıvrımlı şasi bacağı (SH1 sol, SH2 sağ)
    sh_tip_y = y_pcb + SH_L * PX
    for sgn in (-1, 1):
        x0 = CX + sgn * (SHELL_W / 2) * PX
        x_out = CX + sgn * (SHIELD_OUT_W / 2) * PX
        x_hole = CX + sgn * SH_X * PX
        d.path([
            (x0, y_pcb - 8),
            (x_out, y_pcb + 14),
            (x_hole + sgn * 3, sh_tip_y),
            (x_hole - sgn * 3, sh_tip_y),
            (x_out - sgn * 6, y_pcb + 14),
            (x0 - sgn * 5, y_pcb - 2),
        ], METAL, True)

    # 4 dikey sinyal pini (soldan sağa: 1 VBUS, 2 D−, 3 D+, 4 GND)
    pin_tip_y = y_pcb + PIN_L * PX
    for mm_x in PIN_XS:
        px = CX + mm_x * PX
        d.rect(px - 2.5, y_pcb, 5, PIN_L * PX, METAL)

    # Pin 1 üçgen işareti
    d.marker(CX + PIN_XS[0] * PX, y_pcb - 8, down=True)

    # 6 port: tamamı aşağıya (south), 48 px aralıklı
    y_port = 190
    items = [
        ('SH1', CX - SH_X * PX, sh_tip_y, CX - 120, 165),
        ('1 VBUS', CX + PIN_XS[0] * PX, pin_tip_y, CX - 72, 169),
        ('2 D−', CX + PIN_XS[1] * PX, pin_tip_y, CX - 24, 176),
        ('3 D+', CX + PIN_XS[2] * PX, pin_tip_y, CX + 24, 176),
        ('4 GND', CX + PIN_XS[3] * PX, pin_tip_y, CX + 72, 169),
        ('SH2', CX + SH_X * PX, sh_tip_y, CX + 120, 165),
    ]
    for key, ax, ay, bx, yb in items:
        _fan_lead(d, key, ax, ay, bx, y_port, yb, 'south')
        d.label(bx - 23, y_port + 8, 46, 13, key, 9, bold=(key == '1 VBUS'))

    d.label(8, 215, W - 16, 14, 'Önden bakış (yuva boşluğu tarafı) · 1 solda · H 13,7 mm', 9, color=GRAY)


def yan(d):
    """Yan görünüş: dar yan yüz (SH2 / Pin 4 tarafından bakış); sol boşluk, sağ dil."""
    y_top = 18.0
    y_pcb = y_top + BODY_H * PX
    sd = SHELL_D * PX
    md = MOUTH_D * PX

    d.label(CX - 86, 2, 74, 13, '◂ boşluk', 9, 'right', color=GRAY)
    d.label(CX + 12, 2, 74, 13, 'dil ▸', 9, 'left', color=GRAY)

    # Dar metal yan duvar ve ağız flanşı
    d.rect(CX - md / 2, y_top, md, 5, LIGHT)
    d.rect(CX - sd / 2, y_top + 5, sd, BODY_H * PX - 5, LIGHT)

    # Yan duvar tutma yayı (ağız tarafı açık, PCB'ye doğru daralan) ve alt pencere
    d.path([(CX - 8, y_top + 18), (CX - 5, y_top + 56),
            (CX + 5, y_top + 56), (CX + 8, y_top + 18)], '#ffffff', False)
    d.rect(CX - 4, y_top + 48, 8, 5, LIGHT)
    d.rect(CX - 4, y_top + 74, 8, 8, '#ffffff')

    # Şasi bacağı (sol, -1,20 mm) ve sinyal pinleri (sağ, +1,20 mm -> 2,40 mm kayma)
    x_sh = CX - (SH_OFF / 2) * PX
    x_pin = CX + (SH_OFF / 2) * PX
    sh_tip_y = y_pcb + SH_L * PX
    pin_tip_y = y_pcb + PIN_L * PX

    d.path([(x_sh - 6, y_pcb), (x_sh + 6, y_pcb), (x_sh + 4, sh_tip_y), (x_sh - 4, sh_tip_y)], METAL, True)
    d.rect(x_pin - 2.5, y_pcb, 5, PIN_L * PX, METAL)

    # 6 port aşağıya (düz: en yakın uçlar SH2 ve 4 GND; kesikli: arkadakiler)
    y_port = 190
    items = [
        ('SH2', x_sh, sh_tip_y, CX - 118, 166, False),
        ('SH1', x_sh, sh_tip_y, CX - 72, 174, True),
        ('4 GND', x_pin, pin_tip_y, CX - 20, 176, False),
        ('3 D+', x_pin, pin_tip_y, CX + 26, 170, True),
        ('2 D−', x_pin, pin_tip_y, CX + 72, 165, True),
        ('1 VBUS', x_pin, pin_tip_y, CX + 118, 160, True),
    ]
    for key, ax, ay, bx, yb, dashed in items:
        _fan_lead(d, key, ax, ay, bx, y_port, yb, 'south', dashed=dashed)
        d.label(bx - 23, y_port + 8, 46, 13, key, 9, color=GRAY if dashed else INK, bold=(key == '1 VBUS'))

    d.label(8, 215, W - 16, 14, 'Sağdan bakış (SH2 / Pin 4 tarafı) · düz: ön · kesikli: arka', 9, color=GRAY)


def alt(d):
    """Alt görünüş: pin / lehim tarafından bakış (sol–sağ aynalı), PCB delik düzeni."""
    cy = 114.0
    sw, sd = SHELL_W * PX, SHELL_D * PX
    mw, md = MOUTH_W * PX, MOUTH_D * PX

    # Gövde ve ağız flanşı izdüşümü (kesikli)
    drect(d, CX - mw / 2, cy - md / 2, mw, md)
    d.rect(CX - sw / 2, cy - sd / 2, sw, sd, LIGHT)

    y_pin = cy - (SH_OFF / 2) * PX
    y_sh = cy + (SH_OFF / 2) * PX

    # 4 sinyal pini (alttan bakış: sol–sağ aynalı -> 4 GND, 3 D+, 2 D−, 1 VBUS)
    pin_order = ('4 GND', '3 D+', '2 D−', '1 VBUS')
    port_xs = (CX - 87, CX - 29, CX + 29, CX + 87)
    bends = (74, 63, 63, 74)
    y_port = 40
    for key, mm_x, px, yb in zip(pin_order, PIN_XS, port_xs, bends):
        ax = CX + mm_x * PX
        d.circle(ax, y_pin, 9, METAL)
        d.circle(ax, y_pin, 4, '#ffffff')
        _fan_lead(d, key, ax, y_pin - 4.5, px, y_port, yb, 'north')
        d.label(px - 26, 13, 52, 14, key, 9, bold=(key == '1 VBUS'))

    # Pin 1 işareti (sağda!)
    d.marker(CX + PIN_XS[3] * PX, cy + md / 2 + 9, down=False)
    d.label(CX + PIN_XS[3] * PX - 12, cy + md / 2 + 12, 24, 12, '1', 9, bold=True)

    # 2 şasi bacağı deliği (Ø2,20 mm; alttan bakışta SH2 solda, SH1 sağda)
    sh_d = 2.20 * PX
    for key, sgn, axis, lx in (('SH2', -1, 'west', CX - 114), ('SH1', 1, 'east', CX + 84)):
        sx = CX + sgn * SH_X * PX
        d.circle(sx, y_sh, sh_d, METAL)
        d.circle(sx, y_sh, sh_d * 0.55, '#ffffff')
        lead(d, key, (sx + sgn * sh_d / 2, y_sh), (CX + sgn * 102, y_sh), axis)
        d.label(lx, y_sh + 9, 30, 13, key, 9)

    d.label(8, 174, W - 16, 14, 'Alttan bakış (lehim tarafı, aynalı) · 2,5–2,0–2,5 mm · 13,14 mm', 9, color=GRAY)


def sembol(d):
    """Bağlantı sembolü: 4 USB sinyali solda, şasi (SH1, SH2) sağda."""
    bx, by, bw, bh = 74, 14, 188, 178
    d.rect(bx, by, bw, bh, LIGHT)
    d.label(bx + 2, by + 6, bw - 4, 18, 'L-KLS1-181B-W', 12, bold=True)
    d.label(bx + 2, by + 24, bw - 4, 14, 'USB 2.0 Tip-A Dişi · Dikey (180°)', 9, color=GRAY)

    # Sol uçlar: USB 2.0 sinyalleri
    sig_ys = (72, 100, 128, 156)
    for key, y in zip(('1 VBUS', '2 D−', '3 D+', '4 GND'), sig_ys):
        stub(d, bx, y, key, False)
        d.label(bx + 6, y - 7, 68, 14, key, 10, 'left', bold=(key == '1 VBUS'))

    # Sağ uçlar: metal kılıf / şasi bacakları (birleşik metal gövde)
    sh_ys = (90, 144)
    for key, y in zip(('SH1', 'SH2'), sh_ys):
        stub(d, bx + bw, y, key, True)
        d.label(bx + bw - 54, y - 16, 48, 13, key, 10, 'right')
        line(d, (bx + bw - 62, y), (bx + bw, y))
    dline(d, bx + bw - 62, sh_ys[0], sh_ys[1])
    earth(d, bx + bw - 62, sh_ys[1])

    d.label(bx + 2, by + bh - 16, bw - 4, 13, 'SH1–SH2 metal kılıfa bağlıdır', 8, color=GRAY)


PARCA = dict(
    brand='KLS',
    part='L-KLS1-181B-W',
    desc='USB 2.0 Tip-A dişi konnektör · dikey (180°) THT · beyaz izolatör · H 13,7 mm',
    source=SRC,
    source_label='Üretici teknik çizimi (KLS L-KLS1-181B-x)',
    note=('Ölçüler KLS 2026 çiziminden (13,10×5,70×13,70 mm; şasi aralığı 13,14 mm, 2,40 mm kayma; '
          '2018 revizyonunda 13,20 mm / 13,00 mm / 2,50 mm). Pin sırası USB 2.0 Tip-A standardı ve '
          'KLS L-KLS1-1823-X + Same Sky UJ2-AV-TH ile doğrulandı. SH1/SH2 şasi adlandırması çizim konumuna göredir.'),
    pins=PINS,
    w=W,
    views=[
        ('Üst görünüş', 196, ust),
        ('Ön görünüş', 232, on),
        ('Yan görünüş', 232, yan),
        ('Alt görünüş', 196, alt),
        ('Bağlantı sembolü', 206, sembol),
    ],
)
