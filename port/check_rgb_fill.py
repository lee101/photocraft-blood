"""RGB fills over partial coverage and new transparent layers."""
from pathlib import Path
import tempfile

import check_split
from check_fx import oracle
from check_press_layers import psd, layers, runtime_ids


def cases():
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    new = dict(op='layer.new.layer',name='Glaze')
    modes = ('normal multiply screen overlay hardLight darken lighten difference exclusion '
             'softLight colorBurn colorDodge linearBurn linearDodge vividLight linearLight '
             'pinLight hardMix subtract divide darkerColor lighterColor hue saturation color '
             'luminosity dissolve behind clear reflect glow negation xor '
             'paintNetColorBurn paintNetColorDodge').split()
    for mode in modes:
        paint = dict(op='edit.fill',mode=mode,color='#176bca',opacity=65)
        for steps in ([paint],[select,paint],[dict(paint,opacity=100)]):
            yield ['alpha'],steps,1
        yield ['alpha'],[select,dict(paint,color='#176bca89',opacity=38.5)],1
        if mode != 'clear':
            yield ['alpha'],[new,paint],1
            yield ['alpha'],[new,select,paint],1
        if mode not in ('behind','clear'):
            yield ['alpha'],[select,dict(paint,preserveTransparency=True)],1
            yield ['opaque'],[dict(paint,opacity=47)],1


def fixture(folder,workflows=cases):
    # Force PhotoCraft to recompose our saved layers instead of reusing the merged preview.
    (folder/'render-layers').touch()
    (folder/'alpha.psd').write_bytes(psd([(b'norm',255,True,True)],colors=3))
    (folder/'opaque.psd').write_bytes(psd([(b'norm',255,False,True)],colors=3))
    check_split.fixture(folder,workflows)


def compare(folder,workflows=cases, *, implicit_opaque=False):
    check_split.compare(folder,workflows,runtime_ids)
    jobs = list(workflows())
    count = len(jobs)
    for i,(_,steps,_) in enumerate(jobs):
        ref = layers(folder/f'{i}-0.ref.psd')
        for name in (f'{i}-0.psd',f'{i}-0.import.psd',f'{count+i}-0.ref.psd'):
            for a,b in zip(layers(folder/name),ref,strict=True):
                assert a[:-1] == b[:-1],name
                got,want = a[-1],b[-1]
                # A layer extending off canvas can carry an explicit alpha
                # channel where the clipped background has implicit opacity.
                if implicit_opaque:
                    for planes in (got, want):
                        planes.setdefault(-1, bytes([255])*len(planes[0]))
                assert got.keys()==want.keys() and got.get(-1)==want.get(-1),name
                if steps[-1].get('preserveTransparency'):
                    assert got == want,name
                # A cropped new layer may have no stored RGB outside its painted bounds.
                for channel in range(3):
                    if got[channel] != want[channel]:
                        assert all(x==y or not alpha for x,y,alpha in
                                   zip(got[channel],want[channel],want[-1],strict=True)),name


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
