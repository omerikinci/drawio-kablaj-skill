"""ŞABLON — parça modülü biçimini gösterir. '_' ile başladığı için tam derlemeye girmez.
Kopyala, '_' olmadan yeniden adlandır, çizimi doldur.
Dene: python3 <skill>/scripts/derle.py <proje> --sadece _ornek --cikis /tmp/deneme
Gerçek çizim kalitesi için: <skill>/ornekler/parcalar/*.py ve ornekler/onizleme/*.png
"""
from ortak import INK, LIGHT, METAL, GRAY, port, lead, stub, line

PX = 6  # px/mm — tüm görünüşlerde aynı ölçek, mm ölçüsünü PX ile çarp

def ust(d):
    # gövde 10 x 5 mm, iki pim 5,08 mm aralıklı
    d.rect(158-5*PX, 40, 10*PX, 5*PX, LIGHT)
    for key, mm in (('1', -2.54), ('2', 2.54)):
        x = 158+mm*PX
        d.circle(x, 40+2.5*PX, 10, METAL)
        lead(d, key, (x, 40+5*PX), (x, 40+5*PX+30), 'south')   # gövdeden dışarı uzanan uç + port
        d.label(x+3, 40+5*PX+10, 24, 13, key, 10, 'left')   # etiket gövde tarafında, kablo yolunda değil

def sembol(d):
    d.rect(118, 30, 80, 70, '#ffffff')
    for key, y in (('1', 50), ('2', 80)):
        stub(d, 118, y, key, False)            # sola bakan sembol ucu
        d.label(124, y-7, 30, 14, key, 10, 'left')

PARCA = dict(brand='Örnek', part='ŞABLON-2P', desc='Şablon parça', source='https://example.com',
             source_label='Ürün sayfası', note='Pin 1 sol.', pins=('1', '2'),
             views=[('Üst görünüş', 160, ust), ('Bağlantı sembolü', 130, sembol)])
