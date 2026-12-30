"""Check Lab8 native layer samples separately from merged, split and RGB pixels."""
from itertools import permutations
from pathlib import Path
import random
from struct import pack
import tempfile

from psd_tools import PSDImage
import check_split
from check_fx import oracle
from check_inks import source


def cases():
    split = dict(op='channel.split')
    merge = dict(op='channel.merge', mode='lab')
    listing = dict(op='channel.list')
    rgb = dict(op='image.mode.rgb')
    for method in range(4):
        lab = [f'lab{method}']
        yield lab, [listing], 1
        yield lab, [split], 3
        yield lab, [rgb, listing], 1
        yield lab, [split, merge, listing], 1
        yield lab, [dict(split, closeOriginal=False), merge], 2
        yield ['g0', 'g2', f'g{method}'], [merge, listing], 1
    for order in permutations(range(3)):
        start = [split, dict(merge, documents=order)]
        yield ['rgb0'], start+[listing], 1
        yield ['rgb0'], start+[split], 3
        yield ['rgb0'], start+[rgb], 1
        yield ['rgb0','g0'], [dict(op='document.activate',document=0), split,
                              dict(merge,documents=[i+1 for i in order]+[0]), listing], 1
    convert = dict(op='image.mode.lab')
    for method in range(4):
        yield [f'rgb{method}'], [convert,listing], 1
        yield [f'rgb{method}'], [convert,split], 3
        yield [f'rgb{method}'], [convert,rgb], 1
    for color in ('#ffa621','#000000','#ffffff','#132b81','#7f807f','#ff0000','#00ff00','#0000ff'):
        start = [dict(op='edit.fill',color=color), convert]
        yield ['rgb0'], start, 1
        yield ['rgb0'], start+[rgb], 1
    for extra in (dict(op='channel.new', fill='selection'),
                  dict(op='channel.newSpot', name='Varnish', color='#623099', solidity=0.7)):
        start = [dict(op='select.rect',x=6,y=17,width=100,height=47), extra]
        yield ['lab2'], start+[listing], 1
        yield ['lab2'], start+[split], 4
    for end, count in (([],1),([rgb],1),([split],3)):
        yield ['noise3'], [convert]+end, count
        yield ['noise9'], end, count


def fixture(folder, workflows=cases):
    for mode in (3,9):
        header = pack('>4sH6xHIIHH14x', b'8BPS',1,3,101,173,8,mode)
        (folder/f'noise{mode}.psd').write_bytes(header+random.Random(42).randbytes(173*101*3))
    for method in range(4):
        raw = source('rgb',method)
        (folder/f'lab{method}.psd').write_bytes(raw[:24]+b'\0\x09'+raw[26:])
    check_split.fixture(folder,workflows)


def native(path):
    doc = PSDImage.open(path)
    assert len(doc) == 1
    return {info.id: data.get_data(*doc.size,8)
            for info,data in zip(doc[0]._record.channel_info,doc[0]._channels,strict=True)
            if info.id >= 0}


def compare(folder, workflows=cases):
    check_split.compare(folder,workflows)
    idx = len(list(workflows()))
    for i,(_,_,n) in enumerate(workflows()):
        for j in range(n):
            stem = f'{i}-{j}'
            path = folder/(stem+'.ref.psd')
            reference = PSDImage.open(path)
            variants = (stem+'.psd',stem+'.import.psd',f'{idx}-0.ref.psd')
            for f in variants:
                got = PSDImage.open(folder/f).image_resources.get_data(1039)
                assert got == reference.image_resources.get_data(1039), (f, 'ICC')
            if int(reference.color_mode) in (4,9):
                baseline = native(path)
                assert len(baseline) == (4 if int(reference.color_mode) == 4 else 3)
                for f in variants:
                    assert native(folder/f) == baseline, f
            idx += 1


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
