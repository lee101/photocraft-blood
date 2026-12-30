"""Exercise RGB8 to Lab8 mode conversion on a translucent raster and back."""
from pathlib import Path
import tempfile
from check_fx import oracle
from check_press_layers import psd
from check_tiff_laba import native
import check_split


def cases():
    lab = dict(op='image.mode.lab')
    rgb = dict(op='image.mode.rgb')
    select = dict(op='select.rect',x=8,y=11,width=41,height=31)
    paint = dict(op='paint.stroke',points=[[9,11],[45,33]],size=14,opacity=.68,
                 hardness=.64,seed=3,color='#7a3411')
    for edit in ([],[paint],[dict(paint,erase=True)],
                 [select,dict(op='edit.fill',color='#4433bb',opacity=65)]):
        for end in ([],[rgb],[rgb,lab]):
            yield ['source'],[lab,*edit,*end],1


def fixture(folder):
    (folder/'source.psd').write_bytes(psd([(b'norm',255,True,True)],colors=3))
    check_split.fixture(folder,cases)


def compare(folder):
    check_split.compare(folder,cases)
    for i,(_,steps,_) in enumerate(cases()):
        if steps[-1]['op'] == 'image.mode.rgb':
            continue
        target = native(folder/f'{i}-0.ref.psd')
        assert native(folder/f'{i}-0.psd') == target,i
        assert native(folder/f'{i}-0.import.psd') == target,i


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
