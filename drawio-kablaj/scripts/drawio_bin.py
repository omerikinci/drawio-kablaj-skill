"""draw.io masaüstü uygulamasının çalıştırılabilir dosyasını bulur (DRAWIO ortam değişkeni önceliklidir)."""
import os, shutil, sys
from pathlib import Path

ADAYLAR = [
    '/Applications/draw.io.app/Contents/MacOS/draw.io',               # macOS
    '/usr/bin/drawio', '/opt/drawio/drawio', '/snap/bin/drawio',       # Linux
    r'C:\Program Files\draw.io\draw.io.exe',                           # Windows (tüm kullanıcılar)
    os.path.expandvars(r'%LOCALAPPDATA%\Programs\draw.io\draw.io.exe'), # Windows (kullanıcı kurulumu)
]

def drawio():
    env = os.environ.get('DRAWIO')
    if env:
        path = Path(env)
        if path.suffix == '.app':                      # macOS: uygulama paketi verilmişse içindeki ikili
            path = path/'Contents'/'MacOS'/'draw.io'
        if not path.is_file():
            sys.exit(f'DRAWIO={env} geçerli bir draw.io çalıştırılabilir dosyası değil ({path} yok).')
        return str(path)
    for name in ('drawio', 'draw.io'):
        found = shutil.which(name)
        if found:
            return found
    for path in ADAYLAR:
        if Path(path).exists():
            return path
    sys.exit('draw.io masaüstü uygulaması bulunamadı. Kur (https://www.drawio.com) ya da DRAWIO=<yol> ver.')
