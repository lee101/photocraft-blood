"""Compare Reset Transform geometry, live edits and both PSD writers/readers."""
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from psd_tools import PSDImage

from check_fx import oracle
from check_layer_warp import run
from check_smart_interp import SET, compare_jobs, run_jobs
from check_smart_size import EXTRA, prepare

RESET = 'layer.smartObjects.resetTransform'
MASKS = ('distorted','skew','flip','turned','small','scaled')


def cases():
    for name in ('plain','scaled','distorted',*EXTRA,'shared','filtered',
                 'plain-arc','scaled-arc','distorted-arc','plain-mesh','scaled-mesh',
                 'distorted-mesh','turned',
                 *(f'{n}-{op}' for n in MASKS for op in ('mask','filter','free'))):
        for method in (None,'nearest','bilinear','bicubic'):
            before = [dict(op=SET,interpolation=method)] if method else []
            yield name,dict(op=RESET,before=before),[]


def fixture(folder,reuse_inputs=False):
    prepare(folder,reuse_inputs)
    start = [dict(op='open',path='scaled.psd')]
    selection = [dict(op='select_rect',x0=88,y0=96,x1=134,y1=170)]
    run(folder,start+[dict(op='smart.transform',quad=[190,50,190,178,94,178,94,50]),
                      dict(op='save',path='turned.psd')])
    for name in MASKS:
        for suffix,edits in [('mask',[dict(op='layer.layerMask.revealSelection')]),
                             ('filter',[dict(op='filter',value=1)]),
                             ('free',[dict(op='layer.layerMask.hideSelection'),
                                      dict(op='layer.layerMask.linked',linked=False)])]:
            run(folder,[dict(op='open',path=name+'.psd'),*selection,*edits,
                        dict(op='save',path=f'{name}-{suffix}.psd')])
    run_jobs(folder,list(cases()),'transform')


def verify(folder,i,reply,expected):
    def close(a,b):
        assert len(a) == len(b) and max(abs(x-y) for x,y in zip(a,b)) < 1e-7,(i,a,b)
    close(reply['transform'],expected['transform'])
    a,b,c,d,x,y = expected['transform']
    assert [a,b,c,d] == [1,0,0,1]
    masks = []
    for suffix in ('','.ref'):
        layer = PSDImage.open(folder/f'{i}{suffix}.psd')[-1]
        item = layer.smart_object
        close(item.transform_box,[x,y,x+128,y,x+128,y+96,x,y+96])
        if layer.mask:
            mask = layer.mask
            plane = Image.new('L',(256,256),mask.background_color)
            plane.paste(mask.topil(),mask.bbox[:2])
            masks.append(plane)
    if masks:
        assert len(masks) == 2 and ImageChops.difference(*masks).getextrema()[1] <= 1,i


def compare(folder):
    drift = compare_jobs(folder,list(cases()),'reset',verify)
    print('Reference live vs reopened PSD drift (>1):',drift)
    assert drift == [('skew-filter',[dict(op=SET,interpolation='nearest')],254)]


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'smart_warp','engine-core')
        compare(folder)
