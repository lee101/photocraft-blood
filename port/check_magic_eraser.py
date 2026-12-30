"""Magic Eraser: compare damage, background promotion, masks and all layer bytes."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_split
from check_fx import oracle
from check_press_layers import psd, W, H


def pattern(layer, channel):
    def pixel(x, y):
        if channel == -1:
            return (0, 63, 151, 255)[(x//19+y//21)%4]
        return (x//5*6+y//7*2+channel*44+layer*15+(84 if 29<x<34 else 0))%256
    return bytes(pixel(x,y) for y in range(H) for x in range(W))


def cases():
    rect = dict(op='select.rect',x=10,y=10,width=45,height=28)
    click = dict(op='paint.magicEraser',x=24.9,y=20.1)
    for name in ('alpha','opaque','strip','stack'):
        for tol in (0,1,16,32.5,100,255):
            for contiguous in (False,True):
                c = dict(click,tolerance=tol,contiguous=contiguous)
                for steps in ([c],[dict(c,antiAlias=False)],[dict(c,opacity=43)],
                              [rect,c],[dict(rect,ellipse=True,antiAlias=True),c],
                              [dict(c,sampleAllLayers=True)], [dict(c,x=2.1,y=2.9)]):
                    yield [name],steps,1
        for op in (dict(click,x=-.1),dict(click,y=H),dict(click,target=dict(color=1)),
                   dict(click,target=dict(colors=[0,2]))):
            yield [name],[op],1


def inputs(folder):
    (folder/'render-layers').touch()
    for name in ('alpha','opaque','strip','stack'):
        specs = [(b'norm',255,name != 'opaque',True)]
        if name == 'stack':
            specs = [(b'norm',255,False,True),(b'norm',175,True,True)]
        (folder/f'{name}.psd').write_bytes(psd(specs,colors=3,pattern=pattern if name in ('strip','stack') else None))


def fixture(folder):
    inputs(folder)
    check_split.fixture(folder,cases)


def compare(folder):
    check_brush_extent.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
