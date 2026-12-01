"""Katalog sayfalarını PNG olarak dışa aktarır (draw.io masaüstü CLI ile).

Kullanım: python3 onizle.py <katalog.drawio> <cikis_klasoru> [sayfa_no ...] [--olcek 1.4]
Sayfa numaraları 1'den başlar (draw.io --page-index 1 tabanlıdır). Verilmezse tüm sayfalar.
Dosya adları: NN-<sayfa adı>.png
"""
import re, subprocess, sys
from pathlib import Path
import xml.etree.ElementTree as E
sys.path.insert(0, str(Path(__file__).resolve().parent))
from drawio_bin import drawio

args = sys.argv[1:]
if args and args[0] in ('-h', '--help'):
    print(__doc__); sys.exit(0)
if len(args) < 2:
    print(__doc__, file=sys.stderr); sys.exit(2)
olcek = args[args.index('--olcek')+1] if '--olcek' in args else '1.4'
args = [a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or args[i-1] != '--olcek')]
katalog, cikis = Path(args[0]), Path(args[1])
cikis.mkdir(parents=True, exist_ok=True)
adlar = [d.get('name', f'sayfa{i+1}') for i, d in enumerate(E.parse(katalog).getroot())]
sayfalar = [int(a) for a in args[2:]] or range(1, len(adlar)+1)
for n in sayfalar:
    if not 1 <= n <= len(adlar):
        sys.exit(f'sayfa {n} yok: katalogda {len(adlar)} sayfa var (1 tabanlı)')
for n in sayfalar:
    ad = re.sub(r'[^\w.+-]+', '-', adlar[n-1]).strip('-')
    hedef = cikis/f'{n:02d}-{ad}.png'
    r = subprocess.run([drawio(), '--disable-update', '--export', '--page-index', str(n), '--format', 'png',
                        '--scale', olcek, '--output', str(hedef), str(katalog)],
                       capture_output=True, text=True)
    if r.returncode != 0 or not hedef.exists():
        sys.exit(f'dışa aktarma başarısız (sayfa {n}): {(r.stderr or r.stdout).strip()[-800:]}\n'
                 'Başsız Linux\'ta xvfb-run ile çalıştır: xvfb-run -a python3 onizle.py ...')
    print(hedef)
