"""draw.io masaüstü uygulamasında gerçek fare sürüklemesiyle terminal testi (CDP üzerinden).

Kullanım:
  python3 qa.py <kutuphane.xml> [ilk] [son_dahil_degil] [--baslat] [--port 19227]
  --baslat : draw.io'yu kendi geçici profiliyle ve CDP portuyla başlatır, test bitince kapatır.
             (Vermezsen draw.io'yu kendin başlat: draw.io --remote-debugging-port=<port> --user-data-dir=<geçici>)
Gerekir: pip install websocket-client (SKILL.md → Kurulum). Çıkış kodu: 0 = hata yok, 1 = hata var, 2 = kullanım hatası.

Her girdi için: tek grup şekli, her terminal native port, fareyle isabet ediyor, tek bağlantı noktası
port sınırında ve portConstraint yönünde; sonra HER terminalden sürükleyip bir hedefe kablo bağlanıyor mu bakar.
Dikkat: test sürerken aynı makinede draw.io CLI dışa aktarma çalıştırma ve test edilen dosyayı
draw.io'da açık tutma (dosya değişince pencere yeniden yüklenir, bağlantı kopar).
"""
import sys, json, time, os, shutil, subprocess, tempfile, urllib.request
from pathlib import Path
import xml.etree.ElementTree as E
sys.path.insert(0, str(Path(__file__).resolve().parent))


def args():
    import argparse
    ap = argparse.ArgumentParser(prog='qa.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('kutuphane', type=Path, help='şekil kütüphanesi (.xml)')
    ap.add_argument('ilk', nargs='?', type=int, default=0, help='ilk girdi (0 tabanlı)')
    ap.add_argument('son', nargs='?', type=int, help='son girdi (dahil değil)')
    ap.add_argument('--baslat', action='store_true', help="draw.io'yu geçici profille başlat, sonunda kapat")
    ap.add_argument('--port', default=os.environ.get('CDP_PORT', '19227'), help='CDP portu (varsayılan 19227)')
    a = ap.parse_args()
    if not a.kutuphane.is_file():
        ap.error(f'dosya yok: {a.kutuphane}')
    return a


def drawio_baslat(port):
    """draw.io'yu geçici profille başlatır; (süreç, profil) döner."""
    from drawio_bin import drawio
    profil = tempfile.mkdtemp(prefix='kablaj-qa-')
    proc = subprocess.Popen([drawio(), '--disable-update', f'--user-data-dir={profil}',
                             f'--remote-debugging-port={port}'],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return proc, profil


def hazir_bekle(port, proc, sure):
    """CDP sayfası açılıp draw.io'nun Graph/EditorUi sınıfları yüklenene kadar bekler."""
    import cdp
    son = time.time() + sure
    hata = None
    while time.time() < son:
        if proc is not None and proc.poll() is not None:
            raise SystemExit(f'draw.io başlar başlamaz kapandı (çıkış kodu {proc.returncode}). '
                             'Ekranı olmayan Linux\'ta: xvfb-run -a python3 qa.py ...')
        try:
            if cdp.js("typeof Graph!=='undefined' && typeof EditorUi!=='undefined' && typeof Editor!=='undefined'"):
                return
        except Exception as err:          # bağlantı/sayfa henüz hazır değil: yeniden dene
            hata = err
            cdp._ws = None
        time.sleep(0.5)
    ipucu = '' if proc is not None else ' draw.io açık değilse --baslat ekle.'
    raise SystemExit(f'draw.io {sure} sn içinde hazır olmadı (CDP portu {port}): {hata}.{ipucu} '
                     'Ekranı olmayan Linux\'ta xvfb-run -a ile çalıştır.')


def kapat(proc, profil):
    if proc is not None:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill(); proc.wait()
    if profil:
        shutil.rmtree(profil, ignore_errors=True)


static = r"""((xml)=>{
 const g=testGraph,m=g.getModel(); m.clear();
 const blocks=readShapes(xml); if(blocks.length!==1) throw Error('grup sayısı '+blocks.length);
 const block=g.addCell(blocks[0]); g.moveCells([block],80,60);
 const ports=m.getChildren(block).filter(c=>c.value?.hasAttribute?.('terminal'));
 const names=[];
 for(const p of ports){
  const name=p.value.getAttribute('terminal'); names.push(name);
  const s=g.view.getState(p);
  if(!s||!g.isCellConnectable(p)||!s.shape) throw Error('native port değil: '+name);
  const hit=document.elementFromPoint(s.getCenterX(),s.getCenterY());
  if(!s.shape.node.contains(hit)) throw Error('fare isabet etmiyor: '+name+' -> '+hit?.outerHTML.slice(0,120));
  const cs=g.getAllConnectionConstraints(s,true);
  if(cs?.length!==1) throw Error('bağlantı noktası sayısı !=1: '+name);
  const dir=(s.style.portConstraint||'');
  const pt=cs[0].point, want={west:[0,null],east:[1,null],north:[null,0],south:[null,1]}[dir];
  if(!want) throw Error('portConstraint yok: '+name);
  if((want[0]!==null&&pt.x!==want[0])||(want[1]!==null&&pt.y!==want[1])) throw Error('bağlantı noktası '+dir+' kenarında değil: '+name);
 }
 if(new Set(names).size!==names.length) throw Error('tekrarlanan terminal adı: '+names);
 return names;})(XML)"""

drag = r"""((xml,pin)=>{
 const g=testGraph,m=g.getModel(); m.clear();
 const block=g.addCell(readShapes(xml)[0]); g.moveCells([block],80,60);
 const port=m.getChildren(block).find(c=>c.value?.getAttribute?.('terminal')===pin);
 const s=g.view.getState(port); window.testPort=port;
 const b=g.getGraphBounds();
 window.testTarget=g.insertVertex(g.getDefaultParent(),null,'',b.x+b.width+60,b.y+b.height/2,30,30,'shape=rectangle;');
 const pt=MODE?g.getConnectionPoint(s,g.getAllConnectionConstraints(s,true)[0]):{x:s.getCenterX(),y:s.getCenterY()};
 const t=g.view.getState(testTarget);
 return [Math.round(pt.x),Math.round(pt.y),Math.round(t.getCenterX()),Math.round(t.getCenterY())];})(XML,PIN)"""

def mouse(kind, x, y, buttons, button='none'):
    from cdp import rpc
    rpc('Input.dispatchMouseEvent', type=kind, x=x, y=y, button=button, buttons=buttons,
        clickCount=int(kind != 'mouseMoved'))


def test(entries, start, end):
    from cdp import js
    js(r"""(() => {
 document.querySelector('#tester')?.remove(); const shell=document.createElement('div'); shell.id='tester';
 shell.style.cssText='position:fixed;inset:0;background:white;z-index:99999;overflow:hidden';
 document.body.appendChild(shell);
 window.testGraph=new Graph(shell); testGraph.setConnectable(true);
 testGraph.connectionHandler.setEnabled(true); testGraph.allowDanglingEdges=true;
 window.readShapes=(xml)=>EditorUi.prototype.stringToCells.call({editor:new Editor(null,testGraph)},xml);
 return true;})()""")
    total = fails = 0
    for i in range(start, end):
        e = entries[i]; X = json.dumps(e['xml'])
        try:
            names = js(static.replace('XML', X))
        except RuntimeError as err:
            fails += 1; print('HATA', i, e['title'], str(err)[:400]); continue
        bad = 0
        for pin in names:
            # önce portun ortasından, olmazsa bağlantı noktasından (ince sembol uçları) sürükle;
            # draw.io meşgulken tek tük kaçırma olabildiği için her yol iki kez denenir
            for mode in ('false', 'true', 'false', 'true'):
                x, y, tx, ty = js(drag.replace('XML', X).replace('PIN', json.dumps(pin)).replace('MODE', mode))
                mouse('mouseMoved', x-9, y-9, 0); mouse('mouseMoved', x+1, y+1, 0); mouse('mouseMoved', x, y, 0)
                time.sleep(.1); mouse('mouseMoved', x-1, y, 0)
                mouse('mousePressed', x, y, 1, 'left'); mouse('mouseMoved', x, y+22, 1)
                mouse('mouseMoved', tx-1, ty, 1); mouse('mouseMoved', tx, ty, 1); mouse('mouseReleased', tx, ty, 0, 'left')
                ok = js("Object.values(testGraph.model.cells).some(e=>e.edge&&e.source===testPort&&e.target===testTarget)")
                if ok:
                    break
            total += 1
            if not ok:
                bad += 1; print('SÜRÜKLEME BAŞARISIZ', i, e['title'], pin, (x, y))
        if not names:
            bad += 1                     # terminalsiz şekil kablo alamaz: hata say (kontrol.py ile aynı)
        fails += bad
        print('ok' if names and not bad else 'HATA' if names else 'HATA terminal yok', i, e['title'], len(names), 'terminal')
    print(f'toplam sürükleme {total}, hata {fails}')
    return fails


def main():
    a = args()
    os.environ['CDP_PORT'] = a.port
    import cdp
    if cdp.websocket is None:
        raise SystemExit('websocket-client gerekli: pip install websocket-client (SKILL.md → Kurulum)')
    entries = json.loads(E.parse(a.kutuphane).getroot().text)
    end = len(entries) if a.son is None else a.son
    proc = profil = None
    try:
        if a.baslat:
            proc, profil = drawio_baslat(a.port)
        hazir_bekle(a.port, proc, 60 if a.baslat else 5)
        fails = test(entries, a.ilk, end)
    finally:
        kapat(proc, profil)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
