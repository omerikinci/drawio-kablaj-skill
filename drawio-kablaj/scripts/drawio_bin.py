"""draw.io masaüstü uygulamasının çalıştırılabilir dosyasını bulur (DRAWIO ortam değişkeni önceliklidir)."""
import os, shutil, sys
from pathlib import Path

ADAYLAR = [
    '/Applications/draw.io.app/Contents/MacOS/draw.io',               # macOS
    '/usr/bin/drawio', '/opt/drawio/drawio', '/snap/bin/drawio',       # Linux
    r'C:\Program Files\draw.io\draw.io.exe',                           # Windows
]

def drawio():
    if os.environ.get('DRAWIO'):
        return os.environ['DRAWIO']
    for name in ('drawio', 'draw.io'):
        found = shutil.which(name)
        if found:
            return found
    for path in ADAYLAR:
        if Path(path).exists():
            return path
    sys.exit('draw.io masaüstü uygulaması bulunamadı. Kur (https://www.drawio.com) ya da DRAWIO=<yol> ver.')
