"""Nested CMYK folder compositing and editable PSD structure."""
from pathlib import Path
from struct import pack
import random
import tempfile
import logging

from psd_tools import PSDImage
from psd_tools.constants import Tag
import check_split
from check_fx import oracle
from check_press_layers import W,H,inputs as base_inputs
from check_press_clip import ALL


def source(mode,nested,mask,alpha,clip=False,outer=0,colors=4):
    records,data = bytearray(),bytearray()
    count = 0

    def add(name,blend=b'norm',opacity=255,kind=0,masked=False,cut=False,transparent=True):
        nonlocal count
        count += 1
        rng = random.Random(31*count)
        ids = [] if kind else list(range(colors))+([-1] if transparent else [])
        if masked:
            ids.append(-2)
        records.extend(pack('>4iH',0,0,0 if kind else H,0 if kind else W,len(ids)))
        for cid in ids:
            records.extend(pack('>hI',cid,W*H+2))
            data.extend(bytes(2)+rng.randbytes(W*H))
        info = pack('>4iBBxx',0,0,H,W,255,0) if masked else b''
        extra = pack('>I',len(info))+info+bytes(4)+bytes([len(name)])+name
        extra += bytes(-len(extra)%4)
        if kind:
            extra += pack('>8sII4s4s',b'8BIMlsct',12,kind,b'8BIM',blend)
        records.extend(pack('>4s4s4BI',b'8BIM',blend,opacity,cut,0,0,len(extra))+extra)

    add(b'Paper',transparent=alpha)
    add(b'End',kind=3)
    add(b'Base',b'mul ',179)
    if nested:
        add(b'End',kind=3)
    add(b'Art',b'scrn',211,masked=mask)
    add(b'Glaze',b'over',167,cut=clip)
    if nested:
        add(b'Inner',b'pass' if not clip else b'mul ',196,2,mask)
    add(b'Folder',mode,199 if mask else 255,1,mask,outer==1)
    if outer==2:
        add(b'Wash',b'mul ',197,masked=mask,cut=True)
    info = pack('>h',-count if alpha else count)+records+data
    info += bytes(len(info)%2)
    section = pack('>I',len(info))+info+bytes(4)
    return (pack('>4sH6xHIIHH8xI',b'8BPS',1,colors+alpha,H,W,8,colors,len(section))
            +section+bytes(2)+bytes([255])*W*H*(colors+alpha))


MODES = (b'pass',)+ALL


def inputs(folder):
    base_inputs(folder)
    for i,mode in enumerate(MODES):
        for case in range(4):
            (folder/f'g{i}_{case}.psd').write_bytes(source(mode,case>=2,case%2,case!=0,case==3))
        for outer in (1,2):
            for m in (0,1):
                (folder/f'clip{i}_{outer}_{m}.psd').write_bytes(source(mode,True,m,True,True,outer))


def cases():
    for i in range(len(MODES)):
        for case in range(4):
            for steps in ([],[dict(op='layer.hideLayers')],[dict(op='channel.duplicate',channel='Cyan')]):
                yield [f'g{i}_{case}'],steps,1
    group = dict(op='layer.groupLayers',name='Art')
    new = dict(op='layer.new.group',name='Folder')
    ungroup = dict(op='layer.ungroupLayers')
    child = dict(op='layer.new.layer',name='Paint')
    fill = dict(op='edit.fill',color='#204683')
    for name in ('ink00','ink11','three','solo'):
        for steps in ([group],[group,ungroup],[group,dict(group,name='Outer')],[new],
                      [new,child,fill],[group,child,fill],[dict(group,mode='multiply',opacity=60)],
                      [dict(new,mode='screen'),child,fill]):
            yield [name],steps,1
    yield from extra()
    yield from wrapping()


def wrapping():
    for i in (0,1,3,27):
        for name in (f'clip{i}_1_1',f'clip{i}_2_1',f'g{i}_2',f'g{i}_3'):
            yield [name],[dict(op='layer.groupLayers')],1


def extra():
    for i in range(len(MODES)):
        for outer in (1,2):
            for m in (0,1):
                yield [f'clip{i}_{outer}_{m}'],[],1
    for i in (0,1,3,27):
        for cmd in (dict(op='layer.layerMask.edit',density=60,feather=2),
                    dict(op='layer.layerMask.enabled'),dict(op='layer.layerMask.delete'),
                    dict(op='edit.fill',target='mask',color='#4088cc')):
            yield [f'g{i}_3'],[cmd],1


def fixture(folder):
    inputs(folder)
    check_split.fixture(folder,cases)


def records(path):
    image = PSDImage.open(path)
    W,H = image.size
    def item(layer):
        planes = {}
        meta = None
        adjustment = None
        if b'grdm' in layer.tagged_blocks:
            adjustment = ('gradientMap',layer.tagged_blocks.get_data(b'grdm').tobytes())
        if b'hue2' in layer.tagged_blocks:
            adjustment = ('hue',layer.tagged_blocks.get_data(b'hue2').tobytes())
        if b'vibA' in layer.tagged_blocks:
            adjustment = ('vibrance',layer.tagged_blocks.get_data(b'vibA'))
        if b'brit' in layer.tagged_blocks:
            adjustment = ('brightness',layer.tagged_blocks.get_data(b'brit'),
                          layer.tagged_blocks.get_data(b'CgEd'))
        if Tag.BLACK_AND_WHITE in layer.tagged_blocks:
            p = layer.tagged_blocks.get_data(Tag.BLACK_AND_WHITE)
            adjustment = ('blackWhite',p)
        if Tag.PHOTO_FILTER in layer.tagged_blocks:
            p = layer.tagged_blocks.get_data(Tag.PHOTO_FILTER)
            adjustment = ('filter',p.version,p.xyz,p.color_space,p.color_components,p.density,p.luminosity)
        if Tag.SELECTIVE_COLOR in layer.tagged_blocks:
            s = layer.tagged_blocks.get_data(Tag.SELECTIVE_COLOR)
            adjustment = ('selective',s.version,s.method,s.data)
        if Tag.COLOR_BALANCE in layer.tagged_blocks:
            b = layer.tagged_blocks.get_data(Tag.COLOR_BALANCE)
            adjustment = ('balance',b.shadows,b.midtones,b.highlights,b.luminosity)
        if Tag.CHANNEL_MIXER in layer.tagged_blocks:
            m = layer.tagged_blocks.get_data(Tag.CHANNEL_MIXER)
            adjustment = ('mixer',m.version,m.monochrome,m.data,m.unknown)
        if Tag.EXPOSURE in layer.tagged_blocks:
            e = layer.tagged_blocks.get_data(Tag.EXPOSURE)
            adjustment = ('exposure',e.version,e.exposure,e.offset,e.gamma)
        if Tag.INVERT in layer.tagged_blocks:
            adjustment = 'invert'
        if Tag.POSTERIZE in layer.tagged_blocks:
            adjustment = int(layer.tagged_blocks.get_data(Tag.POSTERIZE))
        if Tag.THRESHOLD in layer.tagged_blocks:
            adjustment = ('threshold',int(layer.tagged_blocks.get_data(Tag.THRESHOLD)))
        if Tag.LEVELS in layer.tagged_blocks:
            adjustment = ('levels',layer.tagged_blocks.get_data(Tag.LEVELS).tobytes()[:52])
        if Tag.CURVES in layer.tagged_blocks:
            curve = layer.tagged_blocks.get_data(Tag.CURVES)
            adjustment = ('curves',curve.is_map,curve.count_map,curve.data)
        for c,data in zip(layer._record.channel_info,layer._channels,strict=True):
            cid = int(c.id)
            if (layer.is_group() or adjustment is not None) and cid != -2:
                continue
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
                if cid == -2 and (x < 0 or y < 0 or x+w > W or y+h > H):
                    # A canvas-sized bytearray splices rows at the wrong offsets
                    # for these masks. Compare world coordinates and every byte.
                    planes[cid] = (x,y,w,h,raw)
                    continue
                for row in range(h):
                    offset = (row+y)*W+x
                    full[offset:offset+w] = raw[row*w:(row+1)*w]
            planes[cid] = bytes(full)
        folder = None
        if layer.is_group():
            folder = (int(layer.tagged_blocks.get_data(Tag.SECTION_DIVIDER_SETTING).kind),
                      [item(child) for child in layer])
        return (layer.name,layer.visible,layer.opacity,layer.fill_opacity,layer.blend_mode,
                bool(layer._record.clipping),planes,meta,adjustment,folder)
    return [item(layer) for layer in image]


def normalize(rows):
    for row in rows:
        if isinstance(row,dict) and set(row) in ({'layer'},{'layer','warnings'},{'layer','density','feather'}):
            assert isinstance(row['layer'],int) and row['layer']>0
            row['layer'] = 'active'
    return rows


def compare(folder):
    logging.getLogger('psd_tools.psd.tagged_blocks').setLevel(logging.ERROR)
    check_split.compare(folder,cases,normalize)
    jobs = list(cases())
    for i in range(len(jobs)):
        ref = records(folder/f'{i}-0.ref.psd')
        for path in (f'{i}-0.psd',f'{i}-0.import.psd',f'{i+len(jobs)}-0.ref.psd'):
            assert records(folder/path)==ref,path


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
