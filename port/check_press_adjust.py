"""Compare native CMYK adjustment layers and reopened editable PSDs."""
import json
import logging
from pathlib import Path
import random
from struct import pack
import tempfile

import check_split
from check_fx import oracle
from check_press_layers import W,H,inputs as base_inputs,psd
from check_press_group import records,normalize,source
from check_press_clip import ALL

TAGS = (b'nvrt',b'post'+pack('>Hxx',7))


def inputs(folder):
    base_inputs(folder)
    mask = {2:(pack('>4iBBxx',0,0,H,W,255,0),random.Random(42).randbytes(W*H))}
    for i,mode in enumerate(ALL):
        for j,tag in enumerate(TAGS):
            for case in range(5):
                spec = [(b'norm',255,True,True),(b'mul ',187,True,True),(mode,183,False,True)]
                data = psd(spec,mask if case%2 else None,(2,) if case in (2,3) else (),
                           {2:113} if case>=3 else None,adjustments={2:tag})
                (folder/f'a{i}_{j}_{case}.psd').write_bytes(data)
    (folder/'folder.psd').write_bytes(source(b'pass',True,True,True,True))
    for i,mode in enumerate(ALL):
        for j,tag in enumerate(TAGS):
            spec = [(b'norm',255,True,True),(b'mul ',187,True,True),(mode,183,False,True),
                    (b'over',172,True,True)]
            data = psd(spec,mask,(3,),adjustments={2:tag})
            (folder/f'base{i}_{j}.psd').write_bytes(data)


def cases():
    for i in range(len(ALL)):
        for j in range(len(TAGS)):
            for case in range(5):
                yield [f'a{i}_{j}_{case}'],[],1
    inv = dict(op='layer.newAdjustmentLayer.invert')
    post = dict(op='layer.newAdjustmentLayer.posterize',levels=7)
    select = dict(op='select.rect',x=13,y=4,width=40,height=39,ellipse=True,antiAlias=True)
    for name in ('solo','ink00','ink11','three','folder'):
        for cmd in (inv,post):
            for steps in ([cmd],[cmd,dict(op='layer.hideLayers')],[select,cmd],
                          [dict(cmd,opacity=.5,mode='multiply',name='Proof')],
                          [dict(cmd,opacity=.413,mode='screen')],
                          [cmd,dict(op='layer.layerMask.delete')],
                          [cmd,dict(op='layer.layerMask.edit',density=60,feather=2)],
                          [cmd,dict(op='channel.duplicate',channel='Cyan')],
                          [cmd,dict(op='layer.groupLayers')]):
                yield [name],steps,1
        for steps in ([inv,post],[post,inv],[post,dict(op='layer.setAdjustment',levels=3)],
                      [post,dict(op='layer.setAdjustment')],[inv,inv]):
            yield [name],steps,1
        for n in (2,3,4,5,8,16,31,127,254,255):
            yield [name],[dict(post,levels=n)],1
    yield from bases()


def bases():
    for i in range(len(ALL)):
        for j in range(len(TAGS)):
            yield [f'base{i}_{j}'],[],1
        yield [f'a{i}_1_1'],[dict(op='layer.setAdjustment',levels=9)],1


def fixture(folder,inputs=inputs,cases=cases,rounded=None):
    (folder/'render-layers').touch()
    inputs(folder)
    check_split.fixture(folder,cases)
    path = folder/'cases.json'
    jobs = json.loads(path.read_text())
    refs = {}
    for i,(_,steps,_) in enumerate(cases()):
        if (rounded and rounded(i,steps)) or any('opacity' in step or step.get('pencil') for step in steps):
            refs[f'{i}-0'] = f'{len(jobs)}-0.ref.psd'
            jobs.append(([f'{i}-0.ref'],[dict(op='channel.list')]))
    (folder/'rounded.json').write_text(json.dumps(refs))
    path.write_text(json.dumps(jobs))


def compare(folder,cases=cases,differences=None):
    logging.getLogger('psd_tools.psd.tagged_blocks').setLevel(logging.ERROR)
    check_split.compare(folder,cases,normalize,json.loads((folder/'rounded.json').read_text()),differences)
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
