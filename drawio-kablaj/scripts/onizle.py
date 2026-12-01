"""Katalog sayfalarını PNG olarak dışa aktarır (draw.io masaüstü CLI ile).

Sayfa numaraları 1'den başlar (draw.io --page-index 1 tabanlıdır). Verilmezse tüm sayfalar.
Dosya adları: NN-<sayfa adı>.png
"""
import re, subprocess, sys
from pathlib import Path
import xml.etree.ElementTree as E
sys.path.insert(0, str(Path(__file__).resolve().parent))
from drawio_bin import drawio

import argparse
ap = argparse.ArgumentParser(prog='onizle.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('katalog', type=Path, help='katalog (.drawio)')
ap.add_argument('cikis', type=Path, help='PNG klasörü')
ap.add_argument('sayfa', nargs='*', type=int, help='sayfa numaraları (1 tabanlı; boşsa hepsi)')
ap.add_argument('--olcek', type=float, default=1.4, help='PNG ölçeği (varsayılan 1.4)')
args = ap.parse_args()
if not args.katalog.is_file():
    ap.error(f'dosya yok: {args.katalog}')
katalog, cikis, olcek = args.katalog, args.cikis, str(args.olcek)
if args.olcek <= 0:
    ap.error('--olcek pozitif olmalı')
adlar = [d.get('name', f'sayfa{i+1}') for i, d in enumerate(E.parse(katalog).getroot())]
sayfalar = args.sayfa or range(1, len(adlar)+1)
for n in sayfalar:
    if not 1 <= n <= len(adlar):
        sys.exit(f'sayfa {n} yok: katalogda {len(adlar)} sayfa var (1 tabanlı)')
program = drawio()
cikis.mkdir(parents=True, exist_ok=True)
for n in sayfalar:
    ad = re.sub(r'[^\w.+-]+', '-', adlar[n-1]).strip('-')
    hedef = cikis/f'{n:02d}-{ad}.png'
    r = subprocess.run([program, '--disable-update', '--export', '--page-index', str(n), '--format', 'png',
                        '--scale', olcek, '--output', str(hedef), str(katalog)],
                       capture_output=True, text=True)
    if r.returncode != 0 or not hedef.exists():
        sys.exit(f'dışa aktarma başarısız (sayfa {n}): {(r.stderr or r.stdout).strip()[-800:]}\n'
                 'Başsız Linux\'ta xvfb-run ile çalıştır: xvfb-run -a python3 onizle.py ...')
    print(hedef)
