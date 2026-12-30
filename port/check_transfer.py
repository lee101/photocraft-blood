"""Tab-to-tab transfers against PhotoCraft, including inactive document state."""
from pathlib import Path
import random
from struct import pack
import tempfile

import check_split
from check_fx import oracle


def cases():
    select = dict(op='select.rect', x=5, y=18, width=132, height=73, ellipse=True, antiAlias=True)
    other = dict(select, x=55, y=8, width=106, height=64)
    dup = dict(op='channel.duplicate')
    load = dict(op='select.loadSelection')
    save = dict(op='select.saveSelection')
    listing = dict(op='channel.list')
    first = dict(op='document.activate', document=0)
    second = dict(first, document=1)
    rgb = ['rgb0','rgb1']
    for channel in ('red','green','blue','composite','selection', 'transparency', {'color':2}):
        for invert in (False,True):
            cmd = dict(dup, channel=channel, invert=invert)
            yield rgb, [select, dict(cmd, document='new'),listing], 3
            yield rgb, [select, dict(cmd, document=0),listing,first,listing], 2
            yield rgb, [select, cmd,listing], 2
    for src in ('rgb0','g2'):
        for dst in ('rgb1','g3'):
            for channel in (('composite','blue') if src=='rgb0' else ('gray',)):
                yield [src,dst], [dict(load, document=0, channel=channel), save, listing], 2
                yield [dst,src], [dict(dup, document=0, channel=channel), first, listing], 2
    for kind in ('selected','masked','spot'):
        alpha = dict(op='channel.new', name='Edge', indicates=kind, fill='selection', color='#4288c4', opacity=65)
        if kind == 'spot':
            alpha = dict(op='channel.newSpot', name='Edge', color='#6435ac', solidity=45)
        start = [select,alpha]
        for invert in (False,True):
            cmd = dict(dup, channel='Edge', invert=invert)
            yield rgb, start+[dict(cmd,document='new'), listing], 3
            yield rgb, start+[dict(cmd,document=0),listing,first,listing], 2
            yield rgb, start+[dict(cmd,document=0,name='Test'),first,listing], 2
        for op in ('replace','add','subtract','intersect'):
            yield rgb, start+[first,other,dict(save,channel=0,document=1,operation=op),listing,second,listing], 2
            for invert in (False,True):
                yield rgb, start+[first,other,dict(load,channel=0,document=1,operation=op,invert=invert),save,listing], 2
    for indicates in ('masked','selected'):
        yield rgb, [select,dict(save,indicates=indicates,document=0),listing,first,listing], 2
    for invert in (False,True):
        quick = [select,dict(op='select.editInQuickMaskMode',on=True)]
        cmd = dict(dup,channel='quickMask',invert=invert)
        yield rgb, quick+[dict(cmd,document=0),dict(op='select.editInQuickMaskMode',on=False),first,listing], 2
        yield rgb, quick+[dict(cmd,document='new'),second,dict(op='select.editInQuickMaskMode',on=False)], 3
    yield ['varied'], [dict(dup,channel='composite',document='new')], 2
    yield ['varied'], [dict(load,channel='composite'),save], 1


def fixture(folder):
    header = pack('>4sH6xHIIHHIIIH',b'8BPS',1,3,512,512,8,3,0,0,0,0)
    (folder/'varied.psd').write_bytes(header+random.Random(72).randbytes(512*512*3))
    check_split.fixture(folder,cases)


def compare(folder):
    check_split.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
