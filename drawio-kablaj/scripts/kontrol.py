"""Kütüphanedeki her şekil için statik terminal kontrolü (draw.io gerekmez).
Kullanım: python3 kontrol.py <kutuphane.xml> [ilk] [son_dahil_degil]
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

if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
    print(__doc__); sys.exit(0)
if len(sys.argv) < 2:
    print(__doc__, file=sys.stderr); sys.exit(2)
entries = json.loads(E.parse(sys.argv[1]).getroot().text)
a = int(sys.argv[2]) if len(sys.argv) > 2 else 0
b = int(sys.argv[3]) if len(sys.argv) > 3 else len(entries)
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
