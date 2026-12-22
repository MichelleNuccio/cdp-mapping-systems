"""Render the original geometry through Cairo (Homebrew), without resampling the preview."""
import ctypes as C, ctypes.util, struct,zlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
root=Path(__file__).parent
lib=C.CDLL(C.util.find_library('cairo') or '/opt/homebrew/lib/libcairo.2.dylib')
P,D,I,S=C.c_void_p,C.c_double,C.c_int,C.c_char_p
def fn(name,result,*args):
    f=getattr(lib,'cairo_'+name)
    f.restype=result
    f.argtypes=args
    return f
class Artwork:
    def __init__(self):
        self.items=[]
    def line(self,points,color,width,joint=None):
        self.items.append((np.asarray(points).reshape(-1,2),color,width))
    def polygon(self,points,color):
        self.line(points,color,0)
    def ellipse(self,rect,color):
        x,y,X,Y=rect
        t=np.arange(24)*np.pi/12
        self.polygon(np.column_stack(((X+x+(X-x)*np.cos(t))/2,(Y+y+(Y-y)*np.sin(t))/2)),color)
    def render(self,w,margin=0,vector=False):
        name='Atlantico-10x5ft.svg' if vector else ('Atlantico-HD-sketch.png' if margin else 'Atlantico-150dpi.png')
        path=root/name
        if vector:
            surface=fn('svg_surface_create',P,S,D,D)(bytes(path),w,w/2)
        else:
            surface=fn('image_surface_create',P,I,I,I)(0,w+2*margin,w//2+2*margin)
        ctx=fn('create',P,P)(surface)
        def op(name,*types):
            f=fn(name,None,P,*types)
            return lambda *args:f(ctx,*args)
        move,line=op('move_to',D,D),op('line_to',D,D)
        fill,stroke,pen=op('fill'),op('stroke'),op('set_line_width',D)
        rgb=op('set_source_rgb',D,D,D)
        def ink(c):rgb(*(n/255 for n in bytes.fromhex(c[1:])))
        if margin:
            ink('#faf9f6');op('paint')()
        op('translate',D,D)(margin,margin)
        op('scale',D,D)(w/W,w/W)
        move(0,0);line(W,H/2);line(0,H);op('close_path')();op('clip')()
        ink('#0000ff');op('paint')()
        op('set_line_join',I)(1);op('set_line_cap',I)(1)
        for points,color,width in self.items:
            if not len(points):continue
            ink(color)
            move(*points[0])
            for pt in points[1:]:line(*pt)
            if width:
                pen(width);stroke()
            else:fill()
        assert fn('status',I,P)(ctx)==0
        if not vector:
            assert fn('surface_write_to_png',I,P,S)(surface,bytes(path))==0
        fn('destroy',None,P)(ctx)
        fn('surface_finish',None,P)(surface)
        assert fn('surface_status',I,P)(surface)==0
        fn('surface_destroy',None,P)(surface)
        if vector:
            path.write_text(path.read_text().replace('width="8640" height="4320"', 'width="120in" height="60in"',1))
        if not margin and not vector:
            data=path.read_bytes()
            chunk=b'pHYs'+struct.pack('>IIB',5906,5906,1)
            path.write_bytes(data[:33]+struct.pack('>I',9)+chunk+struct.pack('>I',zlib.crc32(chunk))+data[33:])
        print(name,path.stat().st_size,flush=True)
        return path
# Reuse original coordinates, seed, and stroke widths.
source=(root/'atlantico.py').read_text()
exec(source[0:source.index('mask=Image.new')].replace('p=ImageDraw.Draw(im)','p=Artwork()'))
p.render(8640,vector=True)
for width in [8800,7600,6600,5400]:
    if p.render(width,width//28).stat().st_size<9900000:break
p.render(18000)
