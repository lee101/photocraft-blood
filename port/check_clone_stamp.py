"""Clone Stamp: frozen source, transforms, damage, layer bytes and PSD exchange."""
from pathlib import Path
import tempfile

import check_magic_eraser
import check_split
from check_fx import oracle
from check_presets import factory
from check_press_extent import records


def cases():
    dot = dict(op='paint.cloneStamp',points=[[36,27]],source=[22,15],size=15,hardness=100)
    drag = dict(op='paint.cloneStamp',points=[[17,15,.45],[33,22,.8],[51,30,1]],
                offset=[-10,-3],size=17,hardness=56,opacity=73,flow=59,spacing=23)
    select = dict(op='select.rect',x=20,y=15,width=17,height=11)
    for source in ('opaque','alpha','stack','strip'):
        for cmd in (dot,drag):
            for opts in ({},dict(aligned=False),dict(anchor=[20.5,15.5]),dict(flipH=True),
                         dict(flipV=True),dict(rotation=30),dict(scale=[85,125]),
                         dict(rotation=-45,scale=[150,95],flipH=True),
                         dict(sampleLayer='all'),dict(sampleLayer='currentAndBelow'),
                         dict(mode='multiply'),dict(mode='screen'),dict(mode='behind'),
                         dict(mode='darken'),dict(mode='difference'),dict(mode='overlay'),
                         dict(points=[[5,4],[21,8]]),dict(points=[[35,29]],offset=[140,0]),
                         dict(points=[[18.5,15.5],[33.5,28.5]],offset=[-2.5,1.5])):
                yield [source],[dict(cmd,**opts)],1
            yield [source],[select,cmd],1
            yield [source],[cmd,dict(cmd,offset=[3,5])],1
            for brush in (dict(pressureSize=True),dict(pressureOpacity=True),
                          dict(roundness=.55,angle=30),dict(preset='Hard Pencil')):
                yield [source],[dict(op='tools.setBrush',**brush),cmd],1
    for name in factory():
        yield ['alpha'],[dict(op='tools.setBrush',preset=name,size=17),
                         dict(op='paint.cloneStamp',offset=[-10,-5],
                              points=[[20.5,17.5,.45],[39.5,28.5,.91]],seed=17)],1
    listing = dict(op='cloneSource.list')
    pick = dict(op='cloneSource.set',index=2,source=[21.25,19])
    select = dict(op='cloneSource.select',index=2)
    edit = dict(op='cloneSource.set')
    stamp = dict(op='paint.cloneStamp',points=[[32.5,30],[48,25]],size=13,opacity=68)
    second = dict(stamp,points=[[29,21]],aligned=False)
    for name in ('opaque','alpha','stack','strip'):
        yield [name],[listing,pick,stamp,second,listing,dict(edit,offset=[4,5]),stamp,listing],1
        yield [name],[dict(pick,select=False),listing,select,stamp,dict(edit,clear=True),listing],1
        yield [name],[pick,dict(edit,offset=[2,-4],anchor=[22,17]),stamp,listing],1
        for overlay in ('normal','darken','lighten','difference'):
            yield [name],[dict(op='cloneSource.overlay',show=False,opacity=38.5,autoHide=False,
                               clipped=False,invert=True,blend=overlay),listing],1
        for options in (dict(width=170),dict(height=81),dict(width=75,height=112),
                        dict(scale=[120,80],flipV=True),dict(rotation=45,flipH=True),
                        dict(linked=False,height=150),dict(width=450,rotation=500)):
            yield [name],[dict(pick,**options),stamp,listing,dict(edit,linked=True),second,
                          dict(op='cloneSource.resetTransform'),stamp,listing],1
            yield [name],[dict(pick,**options),dot,dict(stamp,rotation=0),listing],1
        for sample in ('current','currentAndBelow','all'):
            for transform in ({},dict(rotation=18,scale=[106,89])):
                yield [name,'alpha'],[dict(pick,document=0,**transform),
                                      dict(stamp,sampleLayer=sample),listing],2


def identities(replies):
    # Rust allocates process-wide IDs; Blood layer IDs are document-local.
    documents, layers = {}, {}
    for reply in replies:
        for slot in reply.get('sources',[reply]):
            if slot.get('documentId') is None:
                continue
            doc, layer = slot['documentId'], slot['layer']
            assert doc > 0 and layer > 0
            assert documents.setdefault(doc,slot['document']) == slot['document']
            assert len(set(documents.values())) == len(documents)
            slot['documentId'] = slot['document']
            slot['layer'] = layers.setdefault((doc,layer),len(layers))
    return replies


def fixture(folder):
    check_magic_eraser.inputs(folder)
    check_split.fixture(folder,cases)


def compare(folder,workflows=cases):
    check_split.compare(folder,workflows,identities)
    jobs = list(workflows())
    reopen = len(jobs)
    for i,(_,steps,n) in enumerate(jobs):
        for j in range(n):
            ref = records(folder/f'{i}-{j}.ref.psd')
            for path in (f'{i}-{j}.psd',f'{i}-{j}.import.psd',f'{reopen}-0.ref.psd'):
                assert records(folder/path) == ref, (path,steps)
            reopen += 1


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
