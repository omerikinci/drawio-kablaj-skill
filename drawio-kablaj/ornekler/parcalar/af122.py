"""Jinghan AF122 (KCD1-1) — ON–OFF (0–1) mini rocker anahtar, 2 kutup (DPST), 4 terminal."""
from ortak import INK, LIGHT, METAL, GRAY, port, lead, stub, line, dline, drect, tab, dot

PX = 5.2  # px/mm — tüm fiziksel görünüşlerde ortak ölçek
CX = 158.0

# Jinghan KCD1-1 teknik çizimi (https://www.karakoyelektronik.com/urun/af122)
# ve sıra aralığı doğrulaması: Handsontec KCD1-104 (https://www.handsontec.com/dataspecs/switches/KCD1-104-Rocker%20SW.pdf)
FLANGE_L = 21.1      # üst çerçeve uzunluğu (mm)
FLANGE_W = 15.1      # üst çerçeve genişliği (mm)
FLANGE_H = 2.0       # çerçeve kalınlığı (mm)
BODY_TOP_L = 19.0    # panel kesitine oturan gövde uzunluğu (mm)
BODY_BOT_L = 18.5    # alt gövde uzunluğu (mm)
CLIP_L = 21.9        # kilitleme tırnakları dışı (mm)
BODY_W = 13.0        # gövde kısa kenarı (mm)
ACT_W = 10.6         # tuş kısa kenarı (mm)
ACT_H = 4.0          # basık olmayan tuş ucu yüksekliği (Handsontec KCD1-104)
BODY_H = 16.3        # çerçeve üstünden gövde altına yükseklik (mm)
TOTAL_H = 24.8       # çerçeve üstünden bıçak ucuna toplam yükseklik (mm)
TAB_W = 4.8          # faston bıçak genişliği (mm)
TAB_T = 0.8          # faston bıçak kalınlığı (mm)
TAB_L = TOTAL_H - BODY_H  # 8,5 mm bıçak boyu

# 3B koordinatlar: u<0 -> O tarafı (sütun 1), u>0 -> I tarafı (sütun 2); v<0 -> A sırası, v>0 -> B sırası
# Sütun aralığı 8,8 mm (Jinghan çizimi); sıra aralığı O tarafı 8,0 mm, I tarafı 5,0 mm (Jinghan + Handsontec)
U_COL = (-4.9, 3.9)  # (sütun 1 / O tarafı, sütun 2 / I tarafı)
V_HALF = (4.0, 2.5)  # (sütun 1 yarı aralık, sütun 2 yarı aralık)


def ust(d):
    """Üst görünüş (panel yüzü) — I solda, O sağda; arkadaki terminaller kesikli ve aynalı."""
    cy = 76.0
    fw, fh = FLANGE_L * PX, FLANGE_W * PX
    d.rect(CX - fw/2, cy - fh/2, fw, fh, LIGHT, extra='rounded=1;arcSize=10;')
    iw, ih = 17.6 * PX, ACT_W * PX
    d.rect(CX - iw/2, cy - ih/2, iw, ih, '#ffffff', extra='rounded=1;arcSize=8;')
    d.rect(CX - iw/2 + 3, cy - ih/2 + 3, iw - 6, ih - 6, LIGHT)
    line(d, (CX, cy - ih/2 + 3), (CX, cy + ih/2 - 3))
    d.label(CX - 34, cy - 10, 20, 20, 'I', 15, bold=True)
    d.label(CX + 14, cy - 10, 20, 20, 'O', 15, bold=True)
    # Arkadaki 4 terminal (önden bakışta u işareti ters: sol=sütun 2/I, sağ=sütun 1/O)
    for col, (u, vh) in enumerate(zip(U_COL, V_HALF), start=1):
        x = CX - u * PX
        for row, sv in (('A', -1), ('B', 1)):
            y = cy + sv * vh * PX
            key = f'{row}{col}'
            drect(d, x - TAB_W*PX/2, y - 2.5, TAB_W*PX, 5)
            py = 14.0 if row == 'A' else 138.0
            d.label(x + 7, py - 7, 24, 14, key, 10, 'left')
            lead(d, key, (x, y + (-2.5 if row == 'A' else 2.5)), (x, py),
                 'north' if row == 'A' else 'south', dashed=True)
    d.label(32, 155, 252, 14, 'Önden bakış (panel yüzü) · kesikli: arkadaki terminaller', 9, color=GRAY)


def on(d):
    """Ön görünüş (uzun kenar, A sırasından bakış) — O solda, I sağda."""
    yf = 41.0  # çerçeve üst kenarı
    # Eğimli tuş (O basık sol, I kalkık sağ; fotoğraf ve çizimle uyumlu)
    aw = 17.6 * PX
    d.path([(CX - aw/2, yf), (CX - aw/2 + 3, yf - 1.2*PX), (CX, yf - 1.6*PX),
            (CX + aw/2 - 8, yf - ACT_H*PX), (CX + aw/2, yf)], LIGHT, True)
    d.label(CX - 54, 6, 30, 14, 'O', 10, bold=True, color=GRAY)
    d.label(CX + 24, 6, 30, 14, 'I', 10, bold=True, color=GRAY)
    # Çerçeve (21,1 x 2,0 mm)
    fw = FLANGE_L * PX
    d.rect(CX - fw/2, yf, fw, FLANGE_H*PX, LIGHT, extra='rounded=1;arcSize=18;')
    # Gövde (19,0 -> 18,5 mm, toplam 16,3 mm çerçeve üstünden)
    y_bot = yf + BODY_H * PX
    bw = BODY_BOT_L * PX
    d.rect(CX - bw/2, yf + FLANGE_H*PX, bw, (BODY_H - FLANGE_H)*PX, LIGHT)
    # Yan kilitleme tırnakları (21,9 mm)
    clip_out = (CLIP_L - BODY_BOT_L) * PX / 2
    for sx, k in ((CX - bw/2, -1), (CX + bw/2, 1)):
        d.path([(sx, yf + 3.2*PX), (sx + clip_out*k, yf + 5.2*PX),
                (sx + clip_out*k, yf + 10.5*PX), (sx, yf + 12.2*PX)], LIGHT, True)
    # O tarafındaki alt orta yalıtım perdesi (bıçakların arkasında görünür)
    d.rect(CX - bw/2 + 2, y_bot, 7.6*PX, 7.4*PX, '#ffffff')
    # 4,8 mm faston bıçaklar (sütun 1: O tarafı, sütun 2: I tarafı; aralık 8,8 mm)
    y_tip = yf + TOTAL_H * PX
    py = 193.0
    port_xs = ((CX - 37.0, CX - 14.0), (CX + 9.0, CX + 32.0))
    for col, (u, (pxa, pxb)) in enumerate(zip(U_COL, port_xs), start=1):
        x = CX + u * PX
        tab(d, x, y_bot, TAB_W*PX, TAB_L*PX)
        lead(d, f'A{col}', (x - 5, y_tip), (pxa, py), 'south')
        lead(d, f'B{col}', (x + 5, y_tip), (pxb, py), 'south', dashed=True)
        d.label(pxa - 11, py + 7, 22, 13, f'A{col}', 9)
        d.label(pxb - 11, py + 7, 22, 13, f'B{col}', 9, color=GRAY)
    d.label(24, 217, 268, 14, 'A sırasından bakış · düz: ön sıra (A) · kesikli: arka sıra (B)', 9, color=GRAY)


def yan(d):
    """Yan görünüş (kısa kenar, I tarafından bakış) — A solda, B sağda."""
    yf = 41.0
    d.label(103, 6, 110, 14, 'I tarafından', 9, color=GRAY)
    # Tuş (10,6 mm genişlik, 4,0 mm kalkık yükseklik)
    aw = ACT_W * PX
    d.rect(CX - aw/2, yf - ACT_H*PX, aw, ACT_H*PX, LIGHT)
    # Çerçeve (15,1 x 2,0 mm)
    fw = FLANGE_W * PX
    d.rect(CX - fw/2, yf, fw, FLANGE_H*PX, LIGHT, extra='rounded=1;arcSize=18;')
    # Gövde (13,0 mm genişlik) ve yan klips detayı
    y_bot = yf + BODY_H * PX
    bw = BODY_W * PX
    d.rect(CX - bw/2, yf + FLANGE_H*PX, bw, (BODY_H - FLANGE_H)*PX, LIGHT)
    cw = 5.4 * PX
    d.rect(CX - cw/2, yf + 3.0*PX, cw, 9.2*PX, '#ffffff')
    for mm in (4.0, 4.9, 5.8, 6.7):
        line(d, (CX - cw/2 + 2, yf + mm*PX), (CX + cw/2 - 2, yf + mm*PX))
    # Alt orta yalıtım perdesi (A ve B sıraları arasında)
    d.rect(CX - 0.6*PX, y_bot, 1.2*PX, 7.4*PX, LIGHT)
    # 0,8 mm kalınlığında kademeli 4 bıçak (I tarafı içte 5 mm, O tarafı dışta 8 mm)
    y_tip = yf + TOTAL_H * PX
    tw = max(4.2, TAB_T * PX)
    for vh in V_HALF:
        for sv in (-1, 1):
            tab(d, CX + sv * vh * PX, y_bot, tw, TAB_L*PX, hole=False)
    # Portlar: I tarafı yakın (düz: A2, B2), O tarafı arkada (kesikli: A1, B1)
    py = 193.0
    specs = (
        ('A1', CX - V_HALF[0]*PX, CX - 42.0, True),
        ('A2', CX - V_HALF[1]*PX, CX - 18.0, False),
        ('B2', CX + V_HALF[1]*PX, CX + 18.0, False),
        ('B1', CX + V_HALF[0]*PX, CX + 42.0, True),
    )
    for key, tx, px, dashed in specs:
        lead(d, key, (tx, y_tip), (px, py), 'south', dashed=dashed)
        d.label(px - 11, py + 7, 22, 13, key, 9, color=GRAY if dashed else INK)
    d.label(24, 217, 268, 14, 'Düz: yakın uç (I tarafı: 2) · kesikli: arka uç (O tarafı: 1)', 9, color=GRAY)


def arka(d):
    """Arka görünüş (terminal tarafı) — O solda (sütun 1), I sağda (sütun 2); A üstte, B altta."""
    cy = 76.0
    fw, fh = FLANGE_L * PX, FLANGE_W * PX
    d.rect(CX - fw/2, cy - fh/2, fw, fh, LIGHT, extra='rounded=1;arcSize=10;')
    bw, bh = BODY_BOT_L * PX, BODY_W * PX
    d.rect(CX - bw/2, cy - bh/2, bw, bh, '#ffffff')
    for x in (CX - fw/2 + 2, CX + fw/2 - 5):
        d.rect(x, cy - 14, 3, 28, LIGHT)
    # O tarafındaki orta yalıtım perdesi (A1 ile B1 arasında)
    d.rect(CX - bw/2 + 2, cy - 3, 7.6*PX, 6, LIGHT)
    d.label(48, cy - 7, 46, 14, 'O tarafı', 9, 'right', color=GRAY)
    d.label(222, cy - 7, 46, 14, 'I tarafı', 9, 'left', color=GRAY)
    for col, (u, vh) in enumerate(zip(U_COL, V_HALF), start=1):
        x = CX + u * PX
        for row, sv in (('A', -1), ('B', 1)):
            y = cy + sv * vh * PX
            key = f'{row}{col}'
            d.rect(x - TAB_W*PX/2 - 2, y - 6, TAB_W*PX + 4, 12, LIGHT)
            d.rect(x - TAB_W*PX/2, y - 2.2, TAB_W*PX, 4.4, METAL)
            py = 14.0 if row == 'A' else 138.0
            d.label(x + 7, py - 7, 24, 14, key, 10, 'left', bold=True)
            lead(d, key, (x, y + (-2.2 if row == 'A' else 2.2)), (x, py),
                 'north' if row == 'A' else 'south')
    d.label(24, 155, 268, 14, 'Terminal tarafından bakış · A ve B iki bağımsız kutup', 9, color=GRAY)


def sembol(d):
    """Bağlantı sembolü — ON–OFF (0–1) DPST rocker anahtar."""
    d.rect(60, 18, 196, 178, LIGHT)
    d.label(62, 24, 192, 18, 'AF122', 12, bold=True)
    d.label(62, 42, 192, 14, 'ON–OFF (0–1) · 2 kutup (DPST)', 9, color=GRAY)
    for k, row in enumerate('AB'):
        yc = 88 + k * 56
        stub(d, 60, yc, f'{row}1', False)
        stub(d, 256, yc, f'{row}2', True)
        d.label(66, yc - 16, 30, 13, f'{row}1', 10, 'left')
        d.label(220, yc - 16, 30, 13, f'{row}2', 10, 'right')
        line(d, (60, yc), (124, yc))
        dot(d, 124, yc, 3)
        line(d, (124, yc), (182, yc - 16))
        line(d, (190, yc), (256, yc))
        d.circle(190, yc, 7, '#ffffff')
    dline(d, 154, 80, 136)
    d.label(62, 172, 192, 14, 'I konumunda A1–A2 ve B1–B2 kapanır', 9, color=GRAY)


PARCA = dict(
    brand='Jinghan',
    part='AF122',
    desc='ON–OFF (0–1) mini rocker anahtar · 2 kutup (DPST) · 4 terminal (KCD1-1) · 19×13 mm panel deliği',
    source='https://www.karakoyelektronik.com/urun/af122',
    source_label='Ürün sayfası ve üretici teknik çizimi (Jinghan KCD1-1)',
    note='Ölçüler ürün sayfasındaki Jinghan KCD1-1 çiziminden (21,1×15,1 mm çerçeve, 19×13 mm panel deliği, 8,8 mm sütun aralığı, 4,8×0,8 mm bıçak) alındı; sıra aralığı (O: 8 mm, I: 5 mm) Handsontec KCD1-104 çizimiyle doğrulandı. A1–A2 ve B1–B2 arka görünüş konum kodlarıdır; iki kutbu süreklilik ölçümüyle doğrula.',
    pins=('A1', 'A2', 'B1', 'B2'),
    views=[
        ('Üst görünüş', 176, ust),
        ('Ön görünüş', 234, on),
        ('Yan görünüş', 234, yan),
        ('Arka görünüş', 176, arka),
        ('Bağlantı sembolü', 208, sembol),
    ],
)
