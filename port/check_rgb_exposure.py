"""RGB8 Exposure layers against the pinned engine and both PSD readers."""
from pathlib import Path
from struct import pack
import tempfile

from check_fx import oracle
import check_press_adjust
from check_rgb_adjust import ALL, inputs as rgb_inputs


def tags():
    for values in ((1.25,-.08,.74),(-2.5,.03,1.4),(0,0,1),(-6,0,1)):
        yield b'expA'+pack('>HfffB',1,*values,1)


def inputs(folder):
    rgb_inputs(folder,tags)


def cases():
    for i in range(len(ALL)):
        for j,_ in enumerate(tags()):
            for case in range(4):
                yield [f'r{i}_{j}_{case}'],[],1
    new = dict(op='layer.newAdjustmentLayer.exposure')
    edit = dict(op='layer.setAdjustment')
    select = dict(op='select.rect',x=9,y=7,width=34,height=38,ellipse=True,antiAlias=True)
    a = dict(new,exposure=.9,offset=-.031,gamma=1.275)
    for name in ('single','stack','opaque','folder'):
        for steps in ([new],[a],[select,a],[a,dict(edit,exposure=-.6)],
                      [a,dict(edit,offset=.1738)],[a,dict(edit,gamma=.7)],
                      [dict(a,opacity=.413,mode='multiply',name='Light')],
                      [dict(new,exposure=21,gamma=0,offset=-.6)],
                      [dict(new,exposure=-21,gamma=11,offset=.6)],
                      [a,dict(op='layer.layerMask.delete')],
                      [a,dict(op='layer.hideLayers')],[a,dict(new,exposure=-2)],
                      [a,dict(op='layer.newAdjustmentLayer.curves',red=[[0,0],[128,190],[255,255]])]):
            yield [name],steps,1


def fixture(folder):
    check_press_adjust.fixture(folder,inputs,cases)


def compare(folder):
    check_press_adjust.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
