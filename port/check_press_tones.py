"""Native CMYK Levels and Curves: editable parameters and rendered samples."""
from pathlib import Path
import logging
import random
from struct import pack
import tempfile

import check_press_adjust
from psd_tools import PSDImage
from psd_tools.constants import Tag
from check_fx import oracle
from check_press_layers import W,H,inputs as base_inputs,psd
from check_press_group import source
from check_press_clip import ALL

LINE = [(0,0),(255,255)]
MASTER = [(0,4),(64,43),(130,172),(230,251),(255,255)]
CYAN = [(10,50),(114,30),(192,238),(246,230)]
BLACK = [(0,255),(135,42),(255,0)]
DEFAULT = (0,255,0,255,100)


def tags():
    levels = [(12,240,7,230,132),(9,251,248,16,75),DEFAULT,(33,33,5,245,100),(0,255,20,195,200)]
    yield b'levl'+pack('>H',2)+b''.join(pack('>5H',*row) for row in levels+[DEFAULT]*24)
    yield b'curv'+pack('>BHI',0,1,31)+b''.join(
        pack('>H',len(row))+b''.join(pack('>HH',y,x) for x,y in row)
        for row in (MASTER,CYAN,LINE,LINE,BLACK))
    yield b'curv'+pack('>BHI',1,1,31)+b''.join(
        bytes((i*m)%256 for i in range(256)) for m in (3,5,1,1,7))


def inputs(folder):
    base_inputs(folder)
    (folder/'folder.psd').write_bytes(source(b'pass',True,True,True,True))
    mask = {2:(pack('>4iBBxx',0,0,H,W,255,0),random.Random(42).randbytes(W*H))}
    for i,mode in enumerate(ALL):
        for j,tag in enumerate(tags()):
            for case in range(4):
                spec = [(b'norm',255,True,True),(b'mul ',187,True,True),(mode,183,False,True)]
                if case==3:
                    spec.append((b'over',172,True,True))
                data = psd(spec,mask if case%2 else None,(case,) if case>=2 else (),
                           {2:113} if case==1 else None,adjustments={2:tag})
                (folder/f't{i}_{j}_{case}.psd').write_bytes(data)


def cases():
    for i in range(len(ALL)):
        for j in range(3):
            for case in range(4):
                yield [f't{i}_{j}_{case}'],[],1
    levels = dict(op='layer.newAdjustmentLayer.levels',inBlack=14,inWhite=237,gamma=1.7,
                  cyan=dict(gamma=.72),black=dict(outBlack=34,outWhite=209))
    curves = dict(op='layer.newAdjustmentLayer.curves',points=MASTER,cyan=CYAN,black=BLACK)
    edit = dict(op='layer.setAdjustment')
    select = dict(op='select.rect',x=13,y=4,width=40,height=39,ellipse=True,antiAlias=True)
    for name in ('solo','ink00','ink11','three','folder'):
        for cmd in (levels,curves):
            for steps in ([dict(op=cmd['op'])],[cmd],[select,cmd],[cmd,dict(op='layer.hideLayers')],
                          [dict(cmd,opacity=.413,mode='multiply',name='Proof')],
                          [cmd,dict(op='layer.layerMask.edit',density=60,feather=2)],
                          [cmd,dict(op='channel.duplicate',channel='Cyan')],[cmd,dict(op='layer.groupLayers')]):
                yield [name],steps,1
        for steps in ([levels,curves],[curves,levels],[levels,dict(edit,gamma=.85,magenta=dict(inBlack=32))],
                      [curves,dict(edit,yellow=BLACK)],[curves,dict(edit,points=CYAN)],
                      [dict(levels,inBlack=200,inWhite=132)],[dict(levels,outWhite=8,outBlack=225)],
                      [dict(curves,points=LINE,black=LINE)]):
            yield [name],steps,1
        for gamma in (.1,.67,.92,1.01,1.16,1.22,1.78,2,3,9.99):
            yield [name],[dict(levels,gamma=gamma)],1
    for i in (0,1,20,21,26):
        yield [f't{i}_0_1'],[dict(edit,black=dict(inBlack=35,gamma=1.21))],1
        yield [f't{i}_1_1'],[dict(edit,magenta=CYAN)],1
    yield from pencils()


def pencils():
    edit = dict(op='layer.setAdjustment')
    ramp = [(i*3)%256 for i in range(256)]
    pencil = dict(op='layer.newAdjustmentLayer.curves',pencil=True,points=ramp,cyan=MASTER,black=BLACK)
    for name in ('solo','ink00','ink11','three','folder'):
        for n in (0,1,3,10):
            yield [name],[dict(pencil,smooth=n)],1
            yield [name],[pencil,dict(edit,smooth=n,yellow=CYAN)],1
        yield [name],[pencil,dict(edit,pencil=False)],1
        yield [name],[dict(pencil,pencil=False)],1
        yield [name],[dict(op=pencil['op'],points=CYAN),dict(edit,pencil=True)],1
    for i in (0,1,20,21,26):
        yield [f't{i}_2_1'],[dict(edit,pencil=True,smooth=2)],1
        yield [f't{i}_2_1'],[dict(edit,pencil=False)],1


def fixture(folder):
    check_press_adjust.fixture(folder,inputs,cases)


def compare(folder):
    # PhotoCraft pencil maps have no optional Crv marker. Check the
    # duplicate point lists explicitly for our spline exports below.
    logging.getLogger('psd_tools.psd.adjustments').setLevel(logging.ERROR)
    check_press_adjust.compare(folder,cases)
    for i,_ in enumerate(cases()):
        for suffix in ('.psd','.import.psd'):
            path = folder/f'{i}-0{suffix}'
            for layer in PSDImage.open(path).descendants():
                curve = layer.tagged_blocks.get_data(Tag.CURVES)
                if curve is None or curve.is_map:
                    continue
                assert curve.extra and len(curve.extra)==len(curve.data),path
                for j,item in enumerate(curve.extra):
                    assert item.channel_id==j and item.points==curve.data[j],path


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
