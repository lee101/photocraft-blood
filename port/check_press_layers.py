"""Exchange CMYK8 process plates and independent layer transparency."""
import json
from pathlib import Path
import random
from struct import pack
import tempfile

from psd_tools import PSDImage
import check_split
from check_fx import oracle

W,H = 73,51
MODES = (b'norm',b'mul ',b'scrn',b'over',b'dark',b'lite',b'sLit',b'hLit',b'div ',b'idiv',
         b'lddg',b'lbrn',b'diff',b'smud',b'vLit',b'lLit',b'pLit',b'hMix',b'fsub',b'fdiv')


def psd(specs,masks=None,clipped=(),fills=None,unshaped=(),individual=(),pattern=None,adjustments=None,colors=4,frames=None):
    records, data = bytearray(), bytearray()
    for i,(mode,opacity,alpha,visible) in enumerate(specs):
        rng = random.Random(73+i)
        tag = (adjustments or {}).get(i)
        channels = [] if tag else list(range(colors))+([-1] if alpha else [])
        mask = (masks or {}).get(i)
        if mask:
            channels.append(-2)
        x,y,w,h = (frames or {}).get(i, (0,0,W,H))
        records += pack('>4iH',y,x,0 if tag else y+h,0 if tag else x+w,len(channels))
        for cid in channels:
            raw = rng.randbytes(w*h) if cid != -2 else mask[1]
            if pattern and cid != -2:
                raw = pattern(i,cid)
            records += pack('>hI',cid,len(raw)+2)
            data += bytes(2)+raw
        info = mask[0] if mask else b''
        extra = pack('>I',len(info))+info+bytes(4)+bytes([3])+(b'Ink' if i == 0 else b'Top')
        if fills and i in fills:
            extra += pack('>8sIB3x',b'8BIMiOpa',4,fills[i])
        if i in unshaped:
            extra += pack('>8sII',b'8BIMtsly',4,0)
        if i in individual:
            extra += pack('>8sII',b'8BIMclbl',4,0)
        if tag:
            for block in tag if isinstance(tag,tuple) else (tag,):
                extra += pack('>8sI',b'8BIM'+block[:4],len(block)-4)+block[4:]
                extra += bytes(len(block)%2)
        records += pack('>4s4s4BI',b'8BIM',mode,opacity,i in clipped,0 if visible else 2,0,len(extra))+extra
    transparent = specs[0][2]
    count = len(specs)*(-1 if transparent else 1)
    info = pack('>h',count)+records+data
    info += bytes(len(info)%2)
    section = pack('>I',len(info))+info+bytes(4)
    return (pack('>4sH6xHIIHH8xI',b'8BPS',1,colors+transparent,H,W,8,colors,len(section))
            +section+bytes(2)+bytes([255])*W*H*(colors+transparent))


def inputs(folder):
    for i,mode in enumerate(MODES):
        for t in (0,1):
            (folder/f'ink{i}{t}.psd').write_bytes(psd([(b'norm',255,t,True),(mode,157,True,True)]))
    (folder/'solo.psd').write_bytes(psd([(b'norm',255,True,True)]))
    (folder/'three.psd').write_bytes(psd([(b'norm',255,False,True),
                                          (b'mul ',129,True,True),(b'scrn',211,True,True)]))


def cases():
    hide = dict(op='layer.hideLayers')
    show = dict(op='layer.showLayers')
    for name in ['solo','three']+[f'ink{i}{t}' for i in range(len(MODES)) for t in range(2)]:
        for steps in ([],[hide],[hide,show]):
            yield [name],steps+[dict(op='channel.list')],1
    brush = dict(op='paint.stroke',points=[[20,12],[35,41]],size=11,seed=7)
    fill = dict(op='edit.fill')
    select = dict(op='select.rect',x=13,y=4,width=40,height=39,ellipse=True,antiAlias=True)
    for name in ('solo','ink00','ink11','ink30'):
        for op in (fill,brush,dict(brush,erase=True),dict(fill,colorCmyk=[0,0,0,1])):
            for target in (None,dict(color=3),dict(colors=[0,1,2])):
                cmd = dict(op,color='#4288c4')
                if target:
                    cmd['target'] = target
                yield [name],[cmd],1
                cmd = dict(cmd,opacity=50 if op['op']=='edit.fill' else .5)
                yield [name],[select,cmd],1
    new = dict(op='layer.new.layer',name='Glaze')
    for name in ('solo','ink00','ink11'):
        for steps in ([],[dict(fill,color='#0675cc',opacity=47)],
                      [dict(brush,color='#42009d')],[select,dict(fill,color='#118822')],
                      [dict(brush,color='#42009d'),hide,show]):
            yield [name],[new]+steps,1
        for extra in (dict(op='channel.new',fill='selection'),
                      dict(op='channel.newSpot',color='#210499',name='Coat',solidity=.7)):
            yield [name],[select,extra,dict(op='channel.list')],1


def fixture(folder):
    inputs(folder)
    check_split.fixture(folder,cases)


def layers(path):
    doc = PSDImage.open(path)
    out = []
    for layer in doc:
        samples = {}
        for c,data in zip(layer._record.channel_info,layer._channels,strict=True):
            # PhotoCraft crops new layers to the painted rectangle.
            cid = int(c.id)
            full = bytearray([0 if cid == -1 else 255])*(doc.width*doc.height)
            if layer.width and layer.height:
                raw = data.get_data(layer.width,layer.height,8)
                # Damage from a retouch dab can extend outside the canvas.
                left, right = max(0, layer.left), min(doc.width, layer.right)
                if right > left:
                    for y in range(max(0, layer.top), min(doc.height, layer.bottom)):
                        offset = y*doc.width+left
                        start = (y-layer.top)*layer.width+left-layer.left
                        full[offset:offset+right-left] = raw[start:start+right-left]
            samples[cid] = bytes(full)
        out.append((layer.name,layer.visible,layer.opacity,layer.blend_mode,samples))
    return out


def runtime_ids(replies):
    # Allocation is session-global in Rust and document-local in Blood.
    for reply in replies:
        if isinstance(reply,dict) and set(reply)=={'layer'}:
            assert isinstance(reply['layer'],int) and reply['layer']>0
            reply['layer'] = 'new'
    return replies


def compare(folder):
    check_split.compare(folder,cases,runtime_ids)
    jobs = list(cases())
    for i,(names,steps,_) in enumerate(jobs):
        ref = layers(folder/f'{i}-0.ref.psd')
        if steps[-1]['op']=='channel.list':
            assert [v[-1] for v in ref] == [v[-1] for v in layers(folder/(names[0]+'.psd'))],i
        for path in (f'{i}-0.psd',f'{i}-0.import.psd',f'{len(jobs)+i}-0.ref.psd'):
            assert layers(folder/path) == ref,path


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
