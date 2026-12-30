"""Filter Gallery pixel, command and GEfc descriptor compatibility."""
from pathlib import Path
import tempfile

import check_fx_detail as detail
from check_fx_keycolor import prepare
from check_fx_oil import CROSS
from check_fx import oracle
from check_fx_blur import WIDE, wide_fixture

OP = 'filter.filterGallery'


def chrome(detail=4,smooth=7):
    return dict(filter='chrome',params=dict(detail=detail,smoothness=smooth))


def screen(shape='dot',size=1,contrast=5):
    return dict(filter='halftonePattern',params=dict(patternType=shape,size=size,contrast=contrast))


def gallery(*effects,**kw):
    return dict(op=OP,effects=effects,**kw)


def jobs():
    effects = [chrome(),chrome(0,0),chrome(10,10),chrome(7,3)]
    effects += [screen(shape,r,c) for shape in ('dot','circle','line') for r,c in ((1,5),(3,21),(12,50),(7,0))]
    colors = dict(foreground='#3656ce',background='#efda92')
    stacks = [gallery(e) for e in effects]
    stacks += [gallery(chrome(),screen(),**colors), gallery(screen('line',4,9),chrome(1,2),**colors),
               gallery(screen('circle',3,12),chrome(6,0)|dict(visible=False),screen('dot',2,9),**colors)]
    for step in stacks:
        for src in ('pixels','object','masked'):
            yield src,[step]
        yield 'pixels',[dict(op='select.rect',x=10,y=7,width=42,height=30,feather=2),step]
        yield 'object',[step,dict(op='layer.smartFilter.blendingOptions',opacity=.55,blend='multiply')]
    for step in (stacks[0],stacks[4],stacks[-1]):
        yield 'wide',[step]
        yield 'object',[step,dict(op='filter.lastFilter')]
        yield 'object',[step,dict(op=detail.EDIT,params=dict(effects=[screen('line',7,16)]))]
    for e in (chrome(1.25,9.5),screen(1,5.5,32.75),screen('LINE',10,5),chrome(-2,45)):
        yield 'pixels',[gallery(e)]
        yield 'pixels',[dict(op='filter.gallery.'+e['filter'],**e['params'])]
    yield 'pixels',[gallery(chrome(),dict(filter='halftonePattern',foreground='#ff6543',contrast=9))]


    for step in (stacks[0],stacks[5],stacks[11],stacks[-1]):
        yield 'cross',[step]
        yield 'gray',[step]
        yield 'inset',[step]
    for step in (gallery(screen('line',2.5,6.25)),gallery(dict(filter='halftonePattern',foreground='#1666a0'))):
        yield 'object',[step]


def private(steps):
    e = steps[0]['effects'][0]
    return 'foreground' in e or e.get('params',{}).get('size') == 2.5


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [gallery(),gallery(chrome()|dict(visible=False)),gallery(dict(filter='unknown')),
               gallery(screen('square')),gallery(*([chrome()]*33))]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare,psd_only=('gray',))
    info, = detail.run(folder,[dict(op=OP,list=True)])
    assert {'chrome','halftonePattern'} <= {f['key'] for f in info['filters']}


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'cross':(CROSS,'cross.png'),
                   'inset':(detail.SIZE,'inset.png')},raster=('pixels','gray','cross'),
                   psd_only=('gray',),retained=private,strict=True)
    for i,(src,steps) in enumerate(jobs()):
        if src not in ('pixels','gray','cross'):
            data = (folder/f'{i}.psd').read_bytes()
            assert b'GEfc' in data and (b'openShopFiltersV1' in data) == private(steps),i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
