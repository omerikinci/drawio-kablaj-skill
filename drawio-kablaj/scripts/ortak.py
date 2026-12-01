"""draw.io kablaj çizim yardımcıları.

graph()   -> boş mxGraphModel (model, root)
Drawing   -> hücre üretir: cell / rect / circle / label / path / marker / socket / square
Terminal yardımcıları (kablo bağlanabilen native portlar):
  port(d, ad, x, y, eksen, size=10)   görünür uç dairesi (çap size); tek bağlantı noktası dış kenarda
  lead(d, ad, pin_noktasi, port_merkezi, eksen, dashed=False, size=10)  pinden dışarıdaki porta hat + port
  stub(d, x, y, ad, east)             sembol bacağı (22x3), bağlantı noktası dış uçta
  pinrow(d, [(x, ad)], y, label_above=True, size=10)  alt kenarda düz port sırası (size = etiket yazı boyu)
Çizim yardımcıları: line, dline, drect, tab, screw, earth, fuse, dot
Renkler: INK (çizgi), LIGHT (gövde), METAL (metal kontak), GRAY (ikincil yazı)
"""
import base64
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zlib

INK, LIGHT, METAL = '#161616', '#f1f1f1', '#bcbcbc'
GRAY = '#6b6b6b'


def graph():
    model = ET.Element('mxGraphModel', grid='1', gridSize='10', guides='1', connect='1',
                       arrows='1', page='1', pageScale='1', pageWidth='1120', pageHeight='885')
    root = ET.SubElement(model, 'root')
    ET.SubElement(root, 'mxCell', id='0')
    ET.SubElement(root, 'mxCell', id='1', parent='0')
    return model, root

class Drawing:
    def __init__(self, root, parent, prefix):
        self.root, self.parent, self.prefix = root, parent, prefix
        self.count = 0

    def cell(self, x, y, w, h, style, value='', port=None, tooltip=None):
        self.count += 1
        id_ = f'{self.prefix}-{self.count}'
        container = self.root
        attributes = {'id': id_, 'value': value}
        if port is not None:
            container = ET.SubElement(self.root, 'object', id=id_, label=value, terminal=port,
                                      tooltip=tooltip or f'Pin {port}')
            attributes = {}
        cell = ET.SubElement(container, 'mxCell', attributes, vertex='1', parent=self.parent,
                             style=style, connectable='1' if port is not None else '0')
        ET.SubElement(cell, 'mxGeometry', x=str(x), y=str(y), width=str(w), height=str(h), **{'as':'geometry'})
        return id_

    def rect(self, x,y,w,h, fill='#ffffff', stroke=INK, extra='', port=None):
        return self.cell(x,y,w,h,f'rounded=0;strokeColor={stroke};fillColor={fill};{extra}',port=port)

    def circle(self,x,y,d,fill='#ffffff',stroke=INK,dashed=False,extra=''):
        dash = 'dashed=1;dashPattern=3 2;' if dashed else ''
        self.cell(x-d/2,y-d/2,d,d,f'ellipse;strokeColor={stroke};fillColor={fill};{dash}{extra}')

    def label(self,x,y,w,h,value,size=11,align='center',bold=False,color=INK,link=None):
        id_ = self.cell(x,y,w,h,f'text;html=1;align={align};verticalAlign=middle;spacing=0;'
                            f'whiteSpace=wrap;fontFamily=Helvetica;fontSize={size};fontColor={color};'
                            f'fontStyle={1 if bold else 0};',value)
        if link:
            cell = self.root[-1]
            self.root.remove(cell)
            wrapper = ET.SubElement(self.root,'object',id=id_,label=value,link=link)
            for key in ('id','value'):
                del cell.attrib[key]
            wrapper.append(cell)

    def path(self,points,fill='none',closed=False,dashed=False,stroke=INK,extra=''):
        """Çoklu çizgi / çokgen. dashed=True kesikli çizer; extra ek draw.io stili."""
        x,y = (min(p[i] for p in points) for i in range(2))
        w,h = (max(max(p[i] for p in points)-origin,1) for i,origin in enumerate((x,y)))
        shape = ET.Element('shape', w=str(w), h=str(h), aspect='variable', strokewidth='inherit')
        fore = ET.SubElement(shape,'foreground')
        path = ET.SubElement(fore,'path')
        for i,(px,py) in enumerate(points):
            ET.SubElement(path,'move' if i==0 else 'line',x=str(px-x),y=str(py-y))
        if closed:
            ET.SubElement(path,'close')
        ET.SubElement(fore,'stroke' if fill=='none' else 'fillstroke')
        compressor = zlib.compressobj(wbits=-15)
        data = base64.b64encode(compressor.compress(ET.tostring(shape))+compressor.flush()).decode()
        dash = 'dashed=1;dashPattern=3 2;' if dashed else ''
        self.cell(x,y,w,h,f'shape=stencil({data});strokeColor={stroke};fillColor={fill};{dash}{extra}')

    def marker(self, x,y,down=True):
        sy = 1 if down else -1
        self.path([(x-4,y),(x+4,y),(x,y+5*sy)], INK, True)

    def socket(self,x,y,size=12):
        self.rect(x-size/2,y-size/2,size,size)
        self.rect(x-size/2+2,y-size/2+2,size-4,size-4, LIGHT)

    def square(self,x,y,size=6):
        self.rect(x-size/2,y-size/2,size,size,METAL)


# ---------- çizim ve terminal yardımcıları ----------
def line(d, a, b):
    d.path([a, b])

def dline(d, x, y1, y2):
    d.cell(x-1, y1, 2, y2-y1, f'shape=line;direction=south;dashed=1;dashPattern=4 3;strokeColor={INK};fillColor=none;')

def drect(d, x, y, w, h):
    d.rect(x, y, w, h, 'none', extra='dashed=1;dashPattern=3 2;')

def tab(d, x, y, w=12, h=32, hole=True):
    r = w/2
    d.path([(x-r, y), (x+r, y), (x+r, y+h-4), (x+r-2, y+h), (x-r+2, y+h), (x-r, y+h-4)], METAL, True)
    if hole and w >= 9:
        d.rect(x-2, y+h-13, 4, 6, '#ffffff', extra='rounded=1;arcSize=50;')

def screw(d, x, y, w):
    d.circle(x, y, w, METAL)
    k = w*0.22
    line(d, (x-k, y+k), (x+k, y-k))
    line(d, (x-k, y-k), (x+k, y+k))

def earth(d, x, y):
    line(d, (x, y), (x, y+6))
    for i, half in enumerate((8, 5, 2)):
        line(d, (x-half, y+6+i*3), (x+half, y+6+i*3))

def fuse(d, x, y, w=36, h=12):
    d.rect(x, y-h/2, w, h)
    line(d, (x, y), (x+w, y))

def dot(d, x, y, r=3.5):
    d.circle(x, y, r*2, INK)

def stub(d, x, y, pin, east):
    sx = x if east else x-22
    d.rect(sx, y-1.5, 22, 3, INK, INK,
           f'portConstraint={"east" if east else "west"};points=[[{int(east)},0.5,0]];', port=pin)

DIRS = {'west': (-1, 0, '[[0,0.5,0]]'), 'east': (1, 0, '[[1,0.5,0]]'),
        'north': (0, -1, '[[0.5,0,0]]'), 'south': (0, 1, '[[0.5,1,0]]')}

def port(d, key, x, y, axis, size=10):
    """Visible wire end. Its single connection point sits on the outer edge, facing `axis`,
    so draw.io's orthogonal router leaves the part instead of crossing the drawing."""
    pts = DIRS[axis][2]
    d.cell(x-size/2, y-size/2, size, size,
           f'ellipse;fillColor=#ffffff;strokeColor={INK};pointerEvents=1;'
           f'portConstraint={axis};points={pts};', port=key, tooltip=f'Pin {key}')

def lead(d, key, a, b, axis, dashed=False, size=10):
    """Wire lead from terminal point a to the port centred at b."""
    dx, dy, _ = DIRS[axis]
    ex, ey = b[0]-dx*size/2, b[1]-dy*size/2
    pts = [a, (ex, ey)] if a[0] == ex or a[1] == ey else [a, (a[0], ey) if dx else (ex, a[1]), (ex, ey)]
    d.path(pts, dashed=dashed)
    port(d, key, b[0], b[1], axis, size)

def pinrow(d, items, y, label_above=True, size=10):
    """items: [(x, key)] — terminal ends aligned with the drawing, wires leave downwards."""
    for x, key in items:
        ly = y-19 if label_above else y+8
        d.label(x-18, ly, 36, 13, key, size)
        port(d, key, x, y, 'south')

