"""Hue/Saturation, both slider sets and 8-bit hue range responses."""
from pathlib import Path
import json
import subprocess
from struct import pack
import tempfile

import check_press_adjust
import check_pixel_adjust
import check_press_layers
from check_fx import binary,oracle
from check_mixer import ALL,inputs as stack_inputs

BANDS = ('reds','yellows','greens','cyans','blues','magentas')


def tags(colors):
    for flag in (0,1):
        data = b'hue2'+pack('>HH6h',2,flag<<8,-135,72,4,30,-26,-17)
        for i in range(6):
            data += pack('>7h',*((60*i+x)%360 for x in (-45,-15,15,45)),13*i-22,87-i*20,i*18-32)
        yield data


def inputs(folder):
    stack_inputs(folder,tags)
    check_pixel_adjust.inputs(folder)
    old = check_press_layers.W,check_press_layers.H
    try:
        check_press_layers.W,check_press_layers.H = 313,241
        for alpha in (False,True):
            data = check_press_layers.psd([(b'norm',255,alpha,True)],colors=3)
            (folder/f'large{int(alpha)}.psd').write_bytes(data)
    finally:
        check_press_layers.W,check_press_layers.H = old


def cases():
    new = dict(op='layer.newAdjustmentLayer.hueSaturation')
    edit = dict(op='layer.setAdjustment')
    pixel = dict(op='image.adjustments.hueSaturation')
    sel = dict(op='select.rect',x=9,y=7,width=34,height=38,ellipse=True,antiAlias=True)
    master = dict(hue=-84,saturation=56,lightness=20)
    color = dict(hue=283,colorize=True,saturation=58,lightness=-19)
    mixed = dict(reds=dict(hue=85,saturation=100,lightness=-14,range=[312,340,22,86]),
                 yellows=dict(hue=-32,saturation=-68,lightness=84))
    for colors in (3,4):
        for base in ('single','stack','opaque','folder'):
            name = base+str(colors)
            for params in ({},master,color,mixed,dict(colorize=True),dict(saturation=-100),
                           dict(hue=180,saturation=100),dict(lightness=-45),dict(**master,**mixed)):
                yield [name],[dict(new,**params)],1
            for i,band in enumerate(BANDS):
                yield [name],[dict(new,**{band:dict(hue=70,saturation=-74,lightness=33)})],1
            for bounds in ([0,0,1,1],[340,340,20,20],[78,78,85,113],[320,335,32,32],[42,42,42,42]):
                yield [name],[dict(new,blues=dict(hue=-132,saturation=98,range=bounds))],1
            a,b = dict(new,**master),dict(new,**mixed)
            for steps in ([a,b],[sel,b],[dict(b,opacity=.43,mode='multiply')],
                          [a,dict(edit,colorize=True)],[a,dict(edit,colorize=True),dict(edit,colorize=False)],
                          [a,dict(edit,saturation=17)],[a,dict(edit,masterValues=master,colorizeValues=color)],
                          [b,dict(edit,colorize=True),dict(edit,hue=321),dict(edit,colorize=False)],
                          [dict(new,**color),dict(edit,colorize=False),dict(edit,colorize=True)],
                          [b,dict(edit,reds=dict(hue=300,range=[340,3,1,20]))]):
                yield [name],steps,1
            if base!='folder':
                for params in (master,color,mixed,dict(colorize=True),dict(hue=90,saturation=100)):
                    for steps in ([dict(pixel,**params)],[sel,dict(pixel,**params)]):
                        yield [name],steps,1
        for i in range(len(ALL)):
            for j in range(2):
                for case in range(4):
                    yield [f'm{colors}_{i}_{j}_{case}'],[],1
        for j in range(2):
            yield [f'm{colors}_0_{j}_0'],[dict(edit,colorize=not bool(j))],1
        for params in (dict(hue=-27.5,saturation=33.1,lightness=-8.6),
                       dict(colorize=True,hue=359.7,saturation=25.7),
                       dict(cyans=dict(hue=28.4,range=[134.2,165.7,195.2,212.6]))):
            yield [f'stack{colors}'],[dict(new,**params)],1
    yield from check_pixel_adjust.cases([('hueSaturation',dict(**master,**mixed)),('hueSaturation',color)])
    for name in ('large0','large1'):
        for op in (new,pixel):
            for steps in ([dict(op,**color)],[sel,dict(op,**color)]):
                yield [name],steps,1
    yield ['large0'],[dict(new,**color,opacity=.47)],1
    yield ['large0'],[dict(new,**color,mode='overlay')],1


def fixture(folder):
    def rounded(i,steps):
        return any(isinstance(v,float) for step in steps for v in step.values()) or any(
            'cyans' in step and 'range' in step['cyans'] for step in steps)
    check_press_adjust.fixture(folder,inputs,cases,rounded)
    for mode in (3,4):
        commands = [dict(op='open',path=f'mask{mode}.psd'),
                    dict(op='image.adjustments.hueSaturation',target='mask',hue=42)]
        (folder/'mask-job.json').write_text(json.dumps(dict(commands=commands)))
        p = subprocess.run([binary,'--script','mask-job.json'],cwd=folder,capture_output=True)
        assert p.returncode > 0 and b'cannot adjust raster pixels' in p.stderr, (p.returncode,p.stderr)


def compare(folder):
    check_press_adjust.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
