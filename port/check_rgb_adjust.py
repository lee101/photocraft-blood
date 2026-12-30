"""Live RGB8 adjustment layers and PSD interoperability."""
import logging
from pathlib import Path
import random
from struct import pack
import tempfile

import check_press_adjust
from check_fx import oracle
from check_press_layers import W,H,psd
from check_press_group import source
from check_press_tones import MASTER,CYAN,BLACK,DEFAULT
from check_press_clip import ALL


def tags():
    yield b'nvrt'
    yield b'post'+pack('>Hxx',7)
    yield b'thrs'+pack('>Hxx',133)
    levels = [(12,240,7,230,132),(9,251,248,16,75),DEFAULT,(33,33,5,245,100)]
    yield b'levl'+pack('>H',2)+b''.join(pack('>5H',*row) for row in levels+[DEFAULT]*25)
    yield b'curv'+pack('>BHI',0,1,15)+b''.join(
        pack('>H',len(row))+b''.join(pack('>HH',y,x) for x,y in row)
        for row in (MASTER,CYAN,BLACK,[(0,5),(255,227)]))
    yield b'curv'+pack('>BHI',1,1,15)+b''.join(
        bytes((i*m)%256 for i in range(256)) for m in (3,5,1,7))


def inputs(folder,settings=tags):
    base = (b'norm',255,True,True)
    overlay = (b'mul ',187,True,True)
    (folder/'single.psd').write_bytes(psd([base],colors=3))
    (folder/'opaque.psd').write_bytes(psd([(b'norm',255,False,True),overlay],colors=3))
    (folder/'stack.psd').write_bytes(psd([base,overlay],colors=3))
    (folder/'folder.psd').write_bytes(source(b'pass',True,True,True,True,colors=3))
    mask = {2:(pack('>4iBBxx',0,0,H,W,255,0),random.Random(42).randbytes(W*H))}
    for i,mode in enumerate(ALL):
        for j,tag in enumerate(settings()):
            for case in range(4):
                spec = [base,overlay,(mode,183,False,True)]
                if case==3:
                    spec.append((b'over',172,True,True))
                data = psd(spec,mask if case%2 else None,(case,) if case>=2 else (),
                           {2:113} if case==1 else None,adjustments={2:tag},colors=3)
                (folder/f'r{i}_{j}_{case}.psd').write_bytes(data)


def cases():
    for i in range(len(ALL)):
        for j in range(6):
            for case in range(4):
                yield [f'r{i}_{j}_{case}'],[],1
    new = 'layer.newAdjustmentLayer.'
    inv = dict(op=new+'invert')
    post = dict(op=new+'posterize',levels=7)
    threshold = dict(op=new+'threshold',level=118)
    levels = dict(op=new+'levels',inBlack=14,inWhite=237,gamma=1.7,
                  red=dict(gamma=.72),blue=dict(outBlack=34,outWhite=209))
    curves = dict(op=new+'curves',points=MASTER,red=CYAN,blue=BLACK)
    edit = dict(op='layer.setAdjustment')
    select = dict(op='select.rect',x=13,y=4,width=40,height=39,ellipse=True,antiAlias=True)
    for name in ('single','stack','opaque','folder'):
        for cmd in (inv,post,threshold,levels,curves):
            for steps in ([cmd],[select,cmd],[cmd,dict(op='layer.hideLayers')],
                          [dict(cmd,opacity=.413,mode='multiply',name='Proof')],
                          [cmd,dict(op='layer.layerMask.edit',density=60,feather=2)],
                          [cmd,dict(op='layer.layerMask.delete')]):
                yield [name],steps,1
        for steps in ([levels,curves],[inv,post],[threshold,dict(edit,level=194)],
                      [levels,dict(edit,gamma=.85,green=dict(inBlack=32))],
                      [curves,dict(edit,green=BLACK)],[curves,dict(edit,points=CYAN)],
                      [dict(curves,pencil=True,smooth=2)],[post,dict(edit,levels=4)]):
            yield [name],steps,1


def fixture(folder):
    check_press_adjust.fixture(folder,inputs,cases)


def compare(folder):
    logging.getLogger('psd_tools.psd.adjustments').setLevel(logging.ERROR)
    check_press_adjust.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
