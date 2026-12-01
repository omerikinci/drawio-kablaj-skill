"""Parça modüllerinden draw.io şekil kütüphanesi (.xml) ve görünüş kataloğu (.drawio) derler.

Kullanım:
  python3 derle.py --init <proje>                 # kablaj.json + parcalar/_ornek.py oluşturur
  python3 derle.py <proje>                        # kütüphane + katalog -> <proje>
  python3 derle.py <proje> --cikis <klasor>       # başka klasöre yaz (deneme için)
  python3 derle.py <proje> --sadece ad1 ad2 --cikis <klasor>   # yalnız bu modüller (taban dahil edilmez)

<proje>/kablaj.json:
  {
    "kutuphane": "konnektor-kutuphanesi.xml",   # çıktı şekil kütüphanesi
    "katalog":   "konnektorler.drawio",         # çıktı katalog (her parçaya bir sayfa)
    "parcalar":  "parcalar",                    # parça modülleri klasörü
    "sira":      ["lcd", "buton"],              # opsiyonel; yoksa '_' ile başlamayan tüm modüller, ada göre
    "taban":     {"girdi": 0, "sayfa": 0}        # opsiyonel; mevcut dosyalardaki ilk N girdi / M sayfa korunur
  }

Parça modülü (<proje>/parcalar/<ad>.py) şunu tanımlar:
  PARCA = dict(
    brand='KLS', part='L-KLS4-EC1101S', desc='tek satır açıklama',
    source='https://...', source_label='Üretici teknik çizimi',
    note='pin sırası kaynağı / doğrulanacaklar (sayfanın altına yazılır)',
    pins=('A', 'C', 'B'),                         # her görünüşte beklenen terminal adları
    views=[(görünüş_adı, yükseklik_px, çizim_fonksiyonu, [opsiyonel bu görünüşün pinleri]), ...],
    w=316,                                        # grup genişliği (opsiyonel, 100..460)
  )
Çizim fonksiyonu f(d) Drawing nesnesine (0,0)-(w,h) içinde çizer; terminaller ortak.port()/lead()/stub() ile.
Görünüş yüksekliği satıra sığmalı: 1-4 görünüş ≤310, 5-6 ≤236, 7-8 ≤170 px.
Parça modülleri 'from ortak import ...' kullanır; bu, derle.py scripts/ klasörünü sys.path'e eklediği için çalışır
(modülü tek başına 'python3 parcalar/x.py' ile çalıştırmak gerekmez).
"""
from pathlib import Path
import importlib.util, json, copy, sys, math, shutil
import xml.etree.ElementTree as E
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ortak import Drawing, graph, INK

EDGE = {'west': ('x', 0), 'east': ('x', 1), 'north': ('y', 0), 'south': ('y', 1)}
VARSAYILAN = {'kutuphane': 'konnektor-kutuphanesi.xml', 'katalog': 'konnektorler.drawio',
              'parcalar': 'parcalar', 'taban': {'girdi': 0, 'sayfa': 0}}


def config(proje):
    cfg = dict(VARSAYILAN)
    path = proje/'kablaj.json'
    if path.exists():
        cfg.update(json.loads(path.read_text(encoding='utf-8')))
    return cfg


def load(parcalar, name):
    path = parcalar/f'{name}.py'
    if not path.exists():
        return None
    sys.path.insert(0, str(parcalar))
    spec = importlib.util.spec_from_file_location(f'parca_{name}', path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.PARCA


def style_of(s):
    return dict(kv.split('=', 1) for kv in s.split(';') if '=' in kv)


def check_terminals(title, ir, w, h, expected):
    names, boxes = [], []
    for obj in ir.findall('./object[@terminal]'):
        name = obj.get('terminal'); names.append(name)
        cell = obj.find('mxCell'); g = cell.find('mxGeometry')
        st = style_of(cell.get('style'))
        x, y, cw, ch = (float(g.get(k)) for k in ('x', 'y', 'width', 'height'))
        assert cell.get('connectable') == '1', (title, name, 'connectable değil')
        axis = st.get('portConstraint'); assert axis in EDGE, (title, name, 'portConstraint yok')
        pts = json.loads(st.get('points', '[]')); assert len(pts) == 1, (title, name, 'tek bağlantı noktası olmalı')
        k, v = EDGE[axis]; assert pts[0][0 if k == 'x' else 1] == v, (title, name, f'bağlantı noktası {axis} kenarında değil')
        assert st.get('pointerEvents') == '1' or st.get('fillColor') not in (None, '', 'none'), (title, name, 'pointerEvents=1 gerekli')
        assert -0.5 <= x and -0.5 <= y and x+cw <= w+0.5 and y+ch <= h+0.5, (title, name, 'terminal grup sınırı dışında', (x, y, cw, ch), (w, h))
        boxes.append((name, x, y, x+cw, y+ch))
    assert names, (title, 'terminal yok')
    assert len(names) == len(set(names)), (title, 'tekrarlanan terminal adı', names)
    assert set(names) == set(expected), (title, 'terminal kümesi farklı', sorted(names), sorted(expected))
    for i, a in enumerate(boxes):
        for b in boxes[i+1:]:
            assert a[3] <= b[1] or b[3] <= a[1] or a[4] <= b[2] or b[4] <= a[2], (title, 'terminaller üst üste', a[0], b[0])


def empty_files():
    lib = E.Element('mxlibrary'); lib.text = '[]'
    return E.Element('mxfile', host='Electron'), lib


def build(proje, out, only):
    cfg = config(proje)
    parcalar = proje/cfg['parcalar']
    names = only or cfg.get('sira') or sorted(p.stem for p in parcalar.glob('*.py') if not p.stem.startswith('_'))
    cat_path, lib_path = proje/cfg['katalog'], proje/cfg['kutuphane']
    taban = cfg.get('taban') or {}
    if not only and cat_path.exists() and lib_path.exists() and (taban.get('girdi') or taban.get('sayfa')):
        catalog, lib = E.parse(cat_path).getroot(), E.parse(lib_path).getroot()
        entries = json.loads(lib.text)[:taban.get('girdi', 0)]
        for page in list(catalog)[taban.get('sayfa', 0):]:
            catalog.remove(page)
    else:
        (catalog, lib), entries = empty_files(), []
    if not names and not entries:
        sys.exit(f'derlenecek parça yok: {parcalar} içinde "_" ile başlamayan bir modül oluştur '
                 '(şablon: parcalar/_ornek.py) ya da kablaj.json "sira" listesini doldur.')
    missing = [n for n in names if not (parcalar/f'{n}.py').exists()]
    if missing:
        sys.exit(f'modül bulunamadı ({parcalar}): {", ".join(missing)}')
    existing = {e['title'] for e in entries}
    for name in names:
        P = load(parcalar, name)
        w = P.get('w', 316); assert 100 <= w <= 460, (name, 'w 100..460 olmalı')
        views = P['views']
        assert views, (name, 'views boş')
        assert P.get('pins'), (name, 'pins boş')
        rows = math.ceil(len(views)/2)
        row_h = min(340, 800//rows)
        model, root = graph()
        model.set('pageHeight', '1020'); model.set('pageWidth', '1120')
        diagram = E.SubElement(catalog, 'diagram', id=f'p-{name}', name=P['part'])
        diagram.append(model)
        d = Drawing(root, '1', 'heading')
        d.label(56, 31, 1008, 42, f"{P['brand']} {P['part']}", 29, 'left', True)
        d.label(56, 76, 1008, 24, P['desc'], 14, 'left')
        d.rect(56, 110, 1008, 1, INK)
        for slot, view in enumerate(views):
            vname, h, fn = view[:3]
            pins = view[3] if len(view) > 3 else P['pins']
            assert h <= row_h-30, (P['part'], vname, f'yükseklik {h} > {row_h-30} (satıra sığmıyor)')
            item, ir = graph()
            title = f"{P['brand']} {P['part']} | {vname}"
            assert title not in existing, ('aynı başlık', title); existing.add(title)
            obj = E.SubElement(ir, 'object', id='part', label='', manufacturer=P['brand'], partNumber=P['part'],
                               view=vname, description=P['desc'], source=P['source'], note=P['note'], tooltip=title)
            group = E.SubElement(obj, 'mxCell', parent='1', vertex='1', connectable='0',
                                 style='group;html=1;recursiveResize=0;')
            E.SubElement(group, 'mxGeometry', x='0', y='0', width=str(w), height=str(h), **{'as': 'geometry'})
            fn(Drawing(ir, 'part', 'detail'))
            check_terminals(title, ir, w, h, pins)
            entries.append(dict(title=title, w=w, h=h, aspect='fixed', xml=E.tostring(item, encoding='unicode')))
            col, row = slot % 2, slot//2
            x, y = 64+col*514, 128+row*row_h
            d.label(x, y, 480, 24, vname, 15, 'left', True)
            for node in list(ir)[2:]:
                node = copy.deepcopy(node)
                node.set('id', f'v{slot}-'+node.get('id'))
                cell = node if node.tag == 'mxCell' else node.find('mxCell')
                if cell.get('parent') == '1':
                    geo = cell.find('mxGeometry')
                    geo.set('x', str(x+(480-w)//2)); geo.set('y', str(y+26))
                else:
                    cell.set('parent', f'v{slot}-'+cell.get('parent'))
                root.append(node)
        d.rect(56, 927, 1008, 1, INK)
        d.label(56, 939, 1008, 35, P['note'], 12, 'left')
        d.label(56, 980, 1008, 22, P.get('source_label', 'Ürün sayfası'), 12, 'left', True, '#235691', P['source'])
        print('ok', name, len(views), 'görünüş')
    lib.text = json.dumps(entries, ensure_ascii=False, indent=2)
    out.mkdir(parents=True, exist_ok=True)
    E.indent(catalog, space='  ')
    E.ElementTree(catalog).write(out/cfg['katalog'], encoding='utf-8', xml_declaration=True)
    E.ElementTree(lib).write(out/cfg['kutuphane'], encoding='utf-8')
    print('girdi', len(entries), 'sayfa', len(catalog), '->', out)


def init(proje):
    (proje/'parcalar').mkdir(parents=True, exist_ok=True)
    cfg = proje/'kablaj.json'
    if not cfg.exists():
        cfg.write_text(json.dumps({k: v for k, v in VARSAYILAN.items() if k != 'taban'}, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    sablon = proje/'parcalar'/'_ornek.py'
    if not sablon.exists():
        shutil.copy(HERE/'sablon_parca.py', sablon)
    print('hazır:', cfg, sablon)


def main():
    import argparse
    ap = argparse.ArgumentParser(prog='derle.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('proje', nargs='?', type=Path, help='kablaj.json ve parcalar/ klasörünü içeren proje')
    ap.add_argument('--init', metavar='PROJE', type=Path, help='yeni proje oluştur (kablaj.json + parcalar/_ornek.py)')
    ap.add_argument('--cikis', metavar='KLASOR', type=Path, help='çıktı klasörü (varsayılan: proje)')
    ap.add_argument('--sadece', metavar='AD', nargs='+', help='yalnız bu modüller (taban dahil edilmez)')
    a = ap.parse_args()
    if a.init:
        if a.proje or a.cikis or a.sadece:
            ap.error('--init tek başına kullanılır')
        init(a.init); return
    if not a.proje:
        ap.error('proje klasörü gerekli (ya da --init PROJE)')
    proje = a.proje.resolve()
    if not proje.is_dir():
        ap.error(f'proje klasörü yok: {proje}')
    if a.sadece and not a.cikis:
        ap.error('--sadece deneme içindir: projenin asıl dosyalarının üzerine yazmamak için --cikis KLASOR ver')
    build(proje, a.cikis or proje, a.sadece or [])


if __name__ == '__main__':
    main()
