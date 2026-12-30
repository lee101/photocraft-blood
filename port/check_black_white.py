"""Black & White adjustment layer commands, rendering and editable blwh PSDs."""
from pathlib import Path
from struct import pack
import tempfile

import check_press_adjust
import check_press_layers
from check_fx import oracle
from check_mixer import ALL,inputs as stack_inputs

KEYS = (b'Rd  ',b'Yllw',b'Grn ',b'Cyn ',b'Bl  ',b'Mgnt')


def tags(colors):
    def header(key,n):
        return pack('>II4sI',0,0,key,n)
    desc = pack('>I',16)+header(b'null',8)
    for key,w in zip(KEYS,(121,-33,18,57,87,54)):
        desc += pack('>I4s4si',0,key,b'long',w)
    desc += pack('>I',7)+b'useTintbool'
    rgb = pack('>I',9)+b'tintColorObjc'+header(b'RGBC',3)
    for key,v in zip(KEYS[::2],(228,135,72)):
        rgb += pack('>I4s4sd',0,key,b'doub',v)
    for tint in (0,1):
        yield b'blwh'+desc+bytes([tint])+rgb


def inputs(folder):
    stack_inputs(folder,tags)
    for i,mode in enumerate(ALL):
        for alpha in (0,1):
            data = check_press_layers.psd([(b'norm',255,alpha,True),(mode,187,True,True)],colors=3)
            (folder/f'rgb{i}_{alpha}.psd').write_bytes(data)
    # Alternating columns, above Auto's sample cap. A fixed even stride
    # would see only one of the two primaries.
    old = check_press_layers.W,check_press_layers.H
    try:
        check_press_layers.W,check_press_layers.H = 512,256
        def stripe(i,cid):
            return bytes([(255,0,0)[cid],(0,255,0)[cid]])*65536
        data = check_press_layers.psd([(b'norm',255,False,True)],colors=3,pattern=stripe)
        (folder/'stripe.psd').write_bytes(data)
    finally:
        check_press_layers.W,check_press_layers.H = old


def cases():
    for colors in (3,4):
        for i in range(len(ALL)):
            for j,_ in enumerate(tags(colors)):
                for case in range(4):
                    yield [f'm{colors}_{i}_{j}_{case}'],[],1
    new = dict(op='layer.newAdjustmentLayer.blackWhite')
    edit = dict(op='layer.setAdjustment')
    select = dict(op='select.rect',x=9,y=7,width=34,height=38,ellipse=True,antiAlias=True)
    a = dict(new,reds=105,yellows=-30,greens=43,cyans=22,blues=87,magentas=12)
    t = dict(a,tint=True,tintColor='#0067e0')
    for name in ('single3','stack3','opaque3','folder3'):
        for steps in ([new],[dict(new,tint=True)],[a],[t],[select,t],
                      [t,dict(edit,reds=345,greens=-255)],[t,dict(edit,tint=False)],
                      [a,dict(edit,tint=True,tintColor=[.34,.072,.521])],
                      [t,dict(edit,blues=-42.5,cyans=37.8)],[dict(a,reds=80000,greens=-40000)],
                      [dict(a,opacity=.413,mode='multiply')],[a,dict(op='layer.layerMask.delete')],
                      [a,dict(op='layer.hideLayers')],[a,dict(op='layer.newAdjustmentLayer.invert')],
                      [t,new],[t,dict(op='layer.layerMask.edit',density=63,feather=2)]):
            yield [name],steps,1
    for j in range(2):
        yield [f'plain{j}'],[],1
    for colors in (3,4):
        yield [f'm{colors}_0_1_0'],[dict(edit,blues=92)],1
    auto = dict(op='image.adjustments.blackWhite.auto')
    for name in ('single3','stack3','opaque3','stripe'):
        for steps in ([auto],[select,auto],[new,auto],[select,t,auto],[a,new,auto]):
            yield [name],steps,1
    # Querying a raster must not change it. Check the returned weights
    # and the unadjusted merged preview, including transparent backdrops.
    for i in range(len(ALL)):
        for alpha in (0,1):
            yield [f'rgb{i}_{alpha}'],[auto],1


def fixture(folder):
    def rounded(i,steps):
        return any(isinstance(s.get('blues'),float) for s in steps)
    check_press_adjust.fixture(folder,inputs,cases,rounded)


def compare(folder):
    check_press_adjust.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
