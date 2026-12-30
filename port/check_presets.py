"""Session brushes and presets: compare reports, damage, samples and PSD exchange."""
import json
from pathlib import Path
import tempfile

import check_brush_extent
import check_magic_eraser
import check_split
from check_fx import oracle, root


def factory():
    for line in (root/'src/brush_factory.blood').read_text().splitlines():
        if 'items.push(' in line:
            yield json.JSONDecoder().raw_decode(line.split('name: ',1)[1])[0]


def cases():
    get = dict(op='brush.get')
    listing = dict(op='brush.presets.list')
    save = dict(op='brush.presets.save',name='Sea Mist')
    pick = dict(op='tools.setBrush',preset='sea mist')
    reset = dict(op='tools.setBrush',reset=True)
    opts = dict(op='tools.setBrush',size=19,hardness=.72,spacing=.13,
                opacity=.71,flow=.68,brush=dict(smoothing=dict(amount=.15)))
    drag = dict(op='paint.stroke',color='#5429cd',points=[[17,14,.35],[27,23,.81],[42,28,1.]],seed=17)
    dot = dict(drag,points=[[24.5,21.5]])
    yield ['alpha'],[get,listing,dict(listing,full=True)],1
    for name in factory():
        load = dict(op='tools.setBrush',preset=name,size=17)
        yield ['alpha'],[opts,load,get,dot,get],1
        yield ['strip'],[opts,dict(drag,preset=name,size=19),get],1
    for source in ('opaque','alpha','stack','strip'):
        for patch in (dict(size=13,hardness=.34),dict(roundness=.57,angle=33),dict(pressureSize=True),
                      dict(transfer=dict(enabled=True,flow=dict(control='penPressure'))),
                      dict(dualBrush=dict(enabled=True,size=12,spacing=.4)),dict(smoothing=dict(amount=.32)),
                      dict(scattering=dict(enabled=True,count=2,scatter=dict(jitter=.3))),
                      dict(pose=dict(overrideTilt=True)),dict(opacity=0),dict(mode='Multiply')):
            edit = dict(op='tools.setBrush',brush=patch)
            yield [source],[opts,edit,drag,get],1
            yield [source],[opts,edit,save,reset,pick,dict(dot,brush=dict(size=11)),get],1
        for capture in (True,False):
            for tool in (True,False):
                custom = dict(save,captureSize=capture,toolSettings=tool,brush=dict(hardness=.33,flow=.82))
                yield [source],[opts,custom,reset,pick,drag,get],1
                yield [source],[opts,custom,dict(save,newPreset=True),dict(pick,presetOccurrence=1),
                                dict(op='brush.presets.update',toolSettings=not tool),listing,
                                dict(op='brush.presets.delete',name='Sea Mist'),pick,dot,get],1
        for tool in ('dodge','burn','sponge','blur','sharpen','smudge'):
            cmd = dict(op='paint.'+tool,points=drag['points'],seed=17)
            yield [source],[opts,cmd,get],1
            yield [source],[opts,dict(op='tools.setBrush',pressureSize=True),cmd,get],1
        for speed in (False,True):
            times = [[12.5,11.5,.5,0,0,0,0],[32.5,20.5,1,0,0,0,16],[52.5,22.5,.75,0,0,0,40]]
            yield [source],[dict(opts,pressureSize=True,spacingEnabled=not speed),
                            dict(op='paint.smudge',points=times,strength=83),get],1
        yield [source],[dict(op='tools.setColors',foreground='#df3223'),dict(save,color=True),
                        dict(op='tools.defaultColors'),pick,dict(op='paint.stroke',points=drag['points']),get],1
        yield [source],[opts,save,dict(op='brush.presets.setCurrent',name='Sea Mist'),
                        dict(op='brush.presets.update',brush=dict(size=11)),pick,drag,listing],1
    move = dict(op='brush.presets.move',name='Sea Mist',group='Coast')
    group = dict(op='brush.presets.moveGroup',group='Coast')
    rename = dict(op='brush.presets.rename',name='Sea Mist',newName=' Sea Spray ')
    order = [opts,save,dict(move,folder=['Fine']),dict(move,name='Chalk',folder=['Dry']),
             dict(move,name='Charcoal',folder=['Dry','Soft'])]
    for changes in ([rename,dict(op='brush.presets.update'),dict(pick,preset='Sea Spray')],
                    [dict(group,index=0)],[dict(group,before='General Brushes')],
                    [dict(group,folder=['Fine'])],[dict(group,folder=['Dry'],before='Fine')],
                    [dict(group,into=dict(group='General Brushes'))],
                    [dict(group,folder=['Dry'],into=dict(group='Coast',folder=['Fine']))],
                    [dict(group,folder=['Dry'],into={})],
                    [dict(group,op='brush.presets.renameGroup',newName='Water')],
                    [dict(group,op='brush.presets.renameGroup',folder=['Dry'],newName='Sketch')],
                    [dict(group,op='brush.presets.deleteGroup',folder=['Dry'])],
                    [dict(group,op='brush.presets.deleteGroup')],
                    [dict(move,group='General Brushes',index=3)],
                    [dict(op='brush.presets.move',name='Chalk',before='Sea Mist')],
                    [dict(save,newPreset=True),dict(move,occurrence=1),dict(op='brush.presets.update')]):
        yield ['alpha'],order+changes+[listing,dot,get],1
    for lock in ('shapeDynamics','smoothing','noise','dualBrush','scattering','buildUp','texture','transfer'):
        control = dict(opts,locks={lock:True},noise=True,buildUpRate=15,spacing=.25)
        for preset in ('Soft Pencil','Charcoal','Airbrush Soft','Dual Grain'):
            yield ['alpha'],[control,dict(pick,preset=preset),dot,get],1
    for tool in ('dodge','burn'):
        for rate in (8,25,100):
            air = dict(opts,buildUp=True,buildUpRate=rate)
            for points in ([[27,20,1,0,0,0,0],[27,20,1,0,0,0,320]],
                           [[14,16,1,0,0,0,0],[34,25,1,0,0,0,155],[42,27,1,0,0,0,277]]):
                yield ['alpha'],[air,dict(op='paint.'+tool,points=points),get],1
        for source in ('strip','stack','opaque','alpha'):
            for band in ('shadows','midtones','highlights'):
                for protect in (True,False):
                    air = dict(opts,buildUp=True,buildUpRate=30,pressureSize=True)
                    points = [[24,20,.5,0,0,0,0],[24,20,1,0,0,0,375],[51,29,.75,0,0,0,475]]
                    cmd = dict(op='paint.'+tool,range=band,protectTones=protect,points=points)
                    yield [source],[air,cmd,get],1
                    yield [source],[air,dict(cmd,exposure=17,flow=50),get],1
    for source in ('strip','stack','opaque','alpha'):
        for op in ('paint.stroke','paint.mixerBrush','paint.blur','paint.smudge','paint.dodge'):
            yield [source],[dict(op='tools.setBrush',preset='Hard Pencil'),
                            dict(op=op,points=drag['points'],seed=17),get],1
        for op in ('paint.pencil','paint.mixerBrush'):
            for setup in (opts,dict(opts,pressureSize=True),dict(opts,pressureOpacity=True),
                          dict(opts,brush=dict(mixer=dict(wet=.35,mix=.63,flow=.4)))):
                yield [source],[setup,dict(drag,op=op),get],1
        for field in ('autoLoad','autoClean','sampleAllLayers'):
            toggle = dict(op='brush.mixer.'+field)
            set_color = dict(op='tools.setColors',foreground='#ce5f27')
            yield [source],[set_color,opts,toggle,get,dict(op='brush.mixer.load'),
                            dict(op='paint.mixerBrush',points=drag['points'],seed=17),toggle,get],1


def fixture(folder):
    check_magic_eraser.inputs(folder)
    check_split.fixture(folder,cases)


def compare(folder):
    check_brush_extent.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
