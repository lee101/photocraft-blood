"""Check native CMYK8 PSD plates, composite, profile, and split/merge order."""
from itertools import permutations
from pathlib import Path
import random
from struct import pack
import tempfile

import check_lab
from check_inks import source
from check_fx import oracle


def cases():
    listing = dict(op='channel.list')
    press = dict(op='image.mode.cmyk')
    rgb = dict(op='image.mode.rgb')
    split = dict(op='channel.split')
    merge = dict(op='channel.merge',mode='cmyk')
    for method in range(4):
        src = [f'press{method}']
        yield src,[listing],1
        yield src,[split],4
        yield src,[split,merge,listing],1
        yield src,[dict(split,closeOriginal=False),merge],2
        yield src,[rgb,listing],1
        for end,count in (([listing],1),([rgb],1),([split],4),([split,merge],1)):
            yield [f'rgb{method}'],[press]+end,count
    for order in permutations(range(4)):
        yield ['press1'],[split,dict(merge,documents=order)],1
    for color in ('#000000','#ffffff','#ff0000','#00ff00','#0000ff','#ababab','#123456'):
        start = [dict(op='edit.fill',color=color),press]
        yield ['rgb0'],start,1
        yield ['rgb0'],start+[rgb],1
    for extra in (dict(op='channel.new',fill='selection'),dict(op='channel.newSpot',color='#623099',name='Varnish',solidity=0.7)):
        start = [dict(op='select.rect',x=6,y=17,width=110,height=50),extra]
        yield ['press0'],start+[listing],1
        yield ['press0'],start+[split],5
        yield ['press0'],start+[split,dict(merge,documents=[0,1,2,3,4]),listing],1
    for name in ('black','noise'):
        yield [name],[listing],1
        yield [name],[rgb],1
        yield [name],[split,merge],1
    yield ['noise3'],[press],1
    yield ['noise3'],[press,rgb],1
    yield ['press3'],[split,dict(op='document.activate',document=3),
                      dict(op='paint.stroke',points=[[12,21],[141,88]],size=13,seed=2,color='#ababab'),merge],1
    for name in ('Cyan','Magenta','Yellow','Black','composite'):
        target = dict(op='channel.target',channel=name)
        yield ['press0'],[target,listing],1
        yield ['press1'],[dict(op='channel.setVisible',channel=name,visible=False),listing],1
        yield ['press0'],[target,dict(op='channel.duplicate',channel=name),listing],1
        yield ['noise'],[dict(op='select.loadSelection',channel=name),
                         dict(op='select.saveSelection',name='Result'),listing],1
    for indices in ([3],[0,3],[1,2,3],[0,1,2,3]):
        yield ['press2'],[dict(op='channel.target',colors=indices),listing],1


def fixture(folder, workflows=cases):
    for method in range(4):
        raw = source('spot',method)
        end = 34+int.from_bytes(raw[30:34],'big')
        (folder/f'press{method}.psd').write_bytes(raw[:24]+bytes([0,4])+bytes(8)+raw[end:])
    header = pack('>4sH6xHIIHH14x', b'8BPS',1,4,101,173,8,4)
    size = 101*173
    (folder/'black.psd').write_bytes(header+b'\xff'*(3*size)+random.Random(23).randbytes(size))
    (folder/'noise.psd').write_bytes(header+random.Random(12).randbytes(4*size))
    check_lab.fixture(folder,workflows)


def compare(folder):
    check_lab.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
