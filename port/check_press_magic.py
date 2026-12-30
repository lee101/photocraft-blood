"""CMYK Magic Eraser: compositing stacks, channel targeting and displaced pixels."""
from pathlib import Path
import tempfile

import check_brush_extent
import check_press_layers
import check_split
from check_fx import oracle
from check_press_extent import FRAMES


def cases():
    rect = dict(op='select.rect',x=7,y=8,width=41,height=26)
    for name in ['solo','three','ink00','ink01','ink10','ink21']+[f'offset{i}' for i in range(len(FRAMES))]:
        for tol in (0,45,135,255):
            c = dict(op='paint.magicEraser',x=23.9,y=14.2,tolerance=tol)
            for steps in ([c],[c,dict(c,x=22.8,y=16.2)],
                          [dict(c,contiguous=False)],[dict(c,opacity=55)],
                          [dict(c,sampleAllLayers=True)],[rect,c],
                          [dict(rect,ellipse=True,antiAlias=True),c],
                          [dict(c,target=dict(color=3))],[dict(c,target=dict(colors=[0,2]))]):
                yield [name],steps,1


def fixture(folder):
    (folder/'render-layers').touch()
    check_press_layers.inputs(folder)
    for i,frame in enumerate(FRAMES):
        specs = [(b'norm',255,False,True),(b'norm',157,True,True)]
        (folder/f'offset{i}.psd').write_bytes(check_press_layers.psd(specs,frames={1:frame}))
    check_split.fixture(folder,cases)


def compare(folder):
    check_brush_extent.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        fixture(root)
        oracle(root,'split','engine-paint')
        compare(root)
