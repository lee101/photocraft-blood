"""CMYK raster masks: verify stored plates, transparency and mask separately."""
from pathlib import Path
from struct import pack
import random
import tempfile

from psd_tools import PSDImage
import check_split
from check_fx import oracle
from check_press_layers import psd, W, H, MODES, inputs as base_inputs


def inputs(folder):
    base_inputs(folder)
    header = pack('>4sH6xHIIHH14x',b'8BPS',1,4,H,W,8,4)
    (folder/'flat.psd').write_bytes(header+random.Random(727).randbytes(4*W*H))
    for i,mode in enumerate(MODES):
        for t in (0,1):
            specs = [(b'norm',255,t,True),(mode,157,True,True)]
            masks = {}
            for j in range(1-t,2):
                x,y = (7,3) if i%2 else (0,0)
                header = pack('>4iBBxx',y,x,H-y,W-x,255*j,i%4)
                raw = random.Random(i+j).randbytes((H-2*y)*(W-2*x))
                masks[j] = header,raw
            (folder/f'm{i}_{t}.psd').write_bytes(psd(specs,masks))


def cases():
    def mask(name,**args):
        return dict(op='layer.layerMask.'+name,**args)
    select = dict(op='select.rect',x=13,y=4,width=40,height=39,ellipse=True,antiAlias=True)
    for i in range(len(MODES)):
        for t in (0,1):
            for steps in ([],[mask('enabled')],[mask('linked')],[mask('delete')],[mask('apply')]):
                yield [f'm{i}_{t}'],steps,1
    for name in ('solo','ink00','ink11','three'):
        for action in ('revealAll','hideAll','fromTransparency','revealSelection','hideSelection'):
            create = ([select] if 'Selection' in action else [])+[mask(action)]
            for steps in ([],[mask('apply')],[mask('enabled')],[mask('reset')]):
                yield [name],create+steps,1
    for name in ('m0_0','m1_1','m3_0','m8_1'):
        for props in (dict(density=60),dict(feather=1.5),dict(density=40,feather=2)):
            yield [name],[mask('edit',**props)],1
        for cmd in (dict(op='edit.fill',target='mask',color='#4088cc'),
                    dict(op='paint.stroke',target='mask',points=[[20,12],[35,41]],size=11,seed=7,color='#4088cc'),
                    dict(op='image.applyImage',target='mask',source=dict(channel='Black')),
                    dict(op='image.applyImage',mask=dict(channel='mask')),
                    dict(op='image.calculations',source1=dict(channel='mask'),source2=dict(channel='Black'))):
            yield [name],[select,cmd],1
    for name in ('m0_0','m1_1','m3_0','m8_1'):
        for density,feather in ((80,.5),(20,4.25),(100,7),(60,14.5)):
            edit = mask('edit',density=density,feather=feather)
            yield [name],[edit],1
            yield [name],[edit,mask('apply')],1
            yield [name],[edit,dict(op='image.applyImage',target='mask',source=dict(channel='Cyan'))],1
    for action in ('revealAll','hideAll','fromTransparency','revealSelection','hideSelection'):
        create = ([select] if 'Selection' in action else [])+[mask(action)]
        for steps in ([],[mask('apply')],[mask('enabled')],[mask('delete')]):
            yield ['flat'],create+steps,1


def fixture(folder):
    inputs(folder)
    check_split.fixture(folder,cases)


def layers(path):
    out = []
    for layer in PSDImage.open(path):
        samples = {}
        meta = None
        for c,data in zip(layer._record.channel_info,layer._channels,strict=True):
            cid = int(c.id)
            x,y,w,h = layer.left,layer.top,layer.width,layer.height
            default = 0 if cid == -1 else 255
            if cid == -2:
                m = layer.mask
                x,y,w,h = m.left,m.top,m.width,m.height
                default = m.background_color
                flags = m._data.flags
                props = m._data.parameters
                params = None if props is None else (props.user_mask_density,props.user_mask_feather)
                meta = (default,flags.mask_disabled,flags.pos_relative_to_layer,params)
            full = bytearray([default])*(W*H)
            if w and h:
                raw = data.get_data(w,h,8)
                for row in range(h):
                    offset = (row+y)*W+x
                    full[offset:offset+w] = raw[row*w:(row+1)*w]
            samples[cid] = bytes(full)
        out.append((layer.name,layer.visible,layer.opacity,layer.blend_mode,meta,samples))
    return out


def runtime_ids(replies):
    for reply in replies:
        if isinstance(reply,dict) and set(reply) in ({'density','feather','layer'},{'layer'}):
            assert isinstance(reply['layer'],int) and reply['layer']>0
            reply['layer'] = 'active'
    return replies


def compare(folder):
    check_split.compare(folder,cases,runtime_ids)
    jobs = list(cases())
    for i in range(len(jobs)):
        ref = layers(folder/f'{i}-0.ref.psd')
        for path in (f'{i}-0.psd',f'{i}-0.import.psd',f'{i+len(jobs)}-0.ref.psd'):
            assert layers(folder/path)==ref,path


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
