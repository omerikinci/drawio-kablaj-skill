"""Kütüphanedeki her şekil için statik terminal kontrolü (draw.io gerekmez).
python3 kontrol.py <kutuphane.xml> [ilk] [son_dahil_degil]
Her terminal: connectable, portConstraint var, tek bağlantı noktası o kenarda, grup içinde,
isimler tekil, terminaller üst üste değil (derle.check_terminals kuralları).
Not: terminal kümesinin PARCA['pins'] ile aynı olduğu yalnız derle.py sırasında kontrol edilir;
bu araç kütüphane dosyasını okur, parça modülünü görmez.
"""
import sys, json
from pathlib import Path
import xml.etree.ElementTree as E
sys.path.insert(0, str(Path(__file__).resolve().parent))
from derle import check_terminals

import argparse
ap = argparse.ArgumentParser(prog='kontrol.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('kutuphane', type=Path, help='şekil kütüphanesi (.xml)')
ap.add_argument('ilk', nargs='?', type=int, default=0, help='ilk girdi (0 tabanlı)')
ap.add_argument('son', nargs='?', type=int, help='son girdi (dahil değil)')
args = ap.parse_args()
if not args.kutuphane.is_file():
    ap.error(f'dosya yok: {args.kutuphane}')
entries = json.loads(E.parse(args.kutuphane).getroot().text)
a = args.ilk
b = len(entries) if args.son is None else args.son
if not entries:
    sys.exit(f'kütüphane boş: {args.kutuphane}')
if not 0 <= a < b <= len(entries):
    ap.error(f'geçersiz aralık [{a}, {b}): kütüphanede {len(entries)} girdi var (0 tabanlı, son dahil değil)')
bad = 0
for i in range(a, b):
    e = entries[i]
    model = E.fromstring(e['xml']); root = model.find('root')
    names = [o.get('terminal') for o in root.findall('./object[@terminal]')]
    try:
        assert names, 'terminal yok'
        check_terminals(e['title'], root, e['w'], e['h'], names)
    except AssertionError as err:
        bad += 1; print('HATA', i, err)
print(f'{b-a} şekil, {bad} hatalı')
sys.exit(1 if bad else 0)
