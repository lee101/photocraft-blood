"""Exchange bilevel and grayscale TIFF, layered TIFF and PSD with PhotoCraft."""
import itertools
import json
import random
import struct
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops
from psd_tools import PSDImage
from check_fx import oracle
from check_layer_warp import run


def packed(folder,i,depth,white):
    w,h = 133,71
    stride = (w*depth+7)//8
    data = random.Random(i).randbytes(stride*h)
    fields = [(256,w),(257,h),(258,depth),(259,1),(262,int(not white)),
              (273,8+2+12*9+4),(277,1),(278,h),(279,len(data))]
    out = bytearray(struct.pack('>2sHIH',b'MM',42,8,len(fields)))
    for tag,value in fields:
        out.extend(struct.pack('>HHIHH',tag,3,1,value,0))
    out.extend(bytes(4))
    (folder/f'{i}.src.tif').write_bytes(out+data)
    mask = (1<<depth)-1
    pixels = bytearray()
    for y in range(h):
        for x in range(w):
            raw = (data[y*stride+x*depth//8]>>(8-depth-x*depth%8))&mask
            pixels.append((mask-raw if white else raw)*255//mask)
    Image.frombytes('L',(w,h),bytes(pixels)).save(folder/f'{i}.expected.png')


def fixture(folder,reuse=False):
    jobs = []
    for mode in ('L','LA','1'):
        if not reuse:
            w,h = 133,71
            source = Image.frombytes('L',(w,h),random.Random(42).randbytes(w*h))
            if mode=='LA':
                source.putalpha(Image.frombytes('L',(w,h),random.Random(34).randbytes(w*h)))
            elif mode=='1':
                source = source.convert('1')
            source.save(folder/f'original-{mode}.png')
            source.save(folder/'base.tif')
        for tiled,big,layers,alpha in itertools.product((False,True),repeat=4):
            i = len(jobs)
            name = f'{i}.src.tif'
            if not reuse:
                flags = ['-t','-w','48','-l','32'] if tiled else ['-s','-r','17']
                if big:
                    flags.extend(['-8','-B'])
                if mode=='LA' and big:
                    flags.extend(['-p','separate'])
                codec = ['none','packbits','lzw','zip'][i%4]
                if mode!='1' and codec in ('lzw','zip'):
                    codec += ':2'
                subprocess.run(['tiffcp',*flags,'-c',codec,'base.tif',name],cwd=folder,check=True)
            steps = []
            if mode!='1' and layers:
                steps = [dict(op='add_layer',name='Top'),dict(op='edit.fill',color='#747474'),
                         dict(op='select.rect',x=9,y=11,width=71,height=34),
                         dict(op='layer.layerMask.revealSelection')]
            if mode!='1' and big:
                steps.extend([dict(op='select.rect',x=15,y=9,width=41,height=54),
                              dict(op='channel.new',name='Matte',fill='selection')])
            jobs.append([name,'Bitmap' if mode=='1' else 'Grayscale',steps,layers,big,alpha])
            run(folder,[dict(op='open',path=name),dict(op='save',path=f'{i}.src.png'),*steps,
                        dict(op='save',path=f'{i}.png'),dict(op='save',path=f'{i}.blood.psd'),
                        dict(op='save',path=f'{i}.blood.tif',tiff_layers=layers,tiff_bigtiff=big,
                             tiff_transparency=alpha,tiff_compression=['none','zip','lzw','packbits'][i%4])])
    for depth,white in itertools.product((1,2,4,8),(True,False)):
        i = len(jobs)
        if not reuse:
            packed(folder,i,depth,white)
        name = f'{i}.src.tif'
        jobs.append([name,'Bitmap' if depth==1 else 'Grayscale',[],False,False,False])
        run(folder,[dict(op='open',path=name),dict(op='save',path=f'{i}.src.png'),
                    dict(op='save',path=f'{i}.png'),dict(op='save',path=f'{i}.blood.psd'),
                    dict(op='save',path=f'{i}.blood.tif',tiff_transparency=False)])
    for new,erase in itertools.product((True,False),repeat=2):
        i = len(jobs)
        name = '16.src.tif'
        steps = [dict(op='add_layer',name='Paint')] if new else []
        steps.append(dict(op='paint.stroke',points=[[12.5,24.5],[104.5,55.5]],color='#4288c4',
                          size=17,hardness=0.64,opacity=0.8,seed=1))
        if erase:
            steps.append(dict(op='paint.stroke',points=[[52,4],[52,68]],size=14,seed=2,erase=True))
        jobs.append([name,'Grayscale',steps,True,False,True])
        run(folder,[dict(op='open',path=name),dict(op='save',path=f'{i}.src.png'),*steps,
                    dict(op='save',path=f'{i}.png'),dict(op='save',path=f'{i}.blood.psd'),
                    dict(op='save',path=f'{i}.blood.tif',tiff_layers=True)])
    (folder/'cases.json').write_text(json.dumps(jobs))


def planes(doc):
    result = []
    for layer in doc:
        canvas = Image.new('LA',doc.size)
        canvas.paste(layer.topil(apply_icc=False),layer.offset)
        mask = None
        if layer.has_mask():
            mask = Image.new('L',doc.size,layer.mask.background_color)
            mask.paste(layer.mask.topil(),layer.mask.bbox[:2])
        result.append((layer.name,canvas.tobytes(),None if mask is None else mask.tobytes()))
    return result


def compare(folder):
    jobs = json.loads((folder/'cases.json').read_text())
    total = exact = reopened = 0
    for i,(name,mode,steps,layers,big,alpha) in enumerate(jobs):
        source = f'{i}.expected.png' if 48<=i<56 else 'original-'+['L','LA','1'][int(name.split('.')[0])//16]+'.png'
        original = Image.open(folder/source).convert('RGBA')
        assert original.convert('RGBa').tobytes()==Image.open(folder/f'{i}.src.png').convert('RGBa').tobytes(),i
        target = Image.frombytes('RGBa',original.size,(folder/f'{i}.rgba').read_bytes())
        straight = Image.frombytes('RGBA',original.size,(folder/f'{i}.straight').read_bytes())
        if big and i < 16:
            with Image.open(folder/f'{i}.blood.tif') as direct:
                assert direct.mode == 'L' and direct.tobytes() == straight.getchannel('R').tobytes()
        if steps:
            ref = PSDImage.open(folder/f'{i}.ref.psd')
            blood = PSDImage.open(folder/f'{i}.blood.psd')
            assert planes(blood)==planes(ref),(i,'layer names, gray, alpha or masks')
        assert (folder/f'{i}.blood.psd').read_bytes()[22:26] == (bytes([0,1,0,0]) if mode=='Bitmap' else bytes([0,8,0,1]))
        for key in ('live','blood.psd','ref.psd','blood.tif','ref.tif'):
            if key=='live':
                path = folder/f'{i}.png'
            else:
                # Flat matte exports intentionally discard alpha. For retained
                # layers compare samples before applying any embedded profile.
                keep = steps and (layers or key.endswith('psd') or alpha or i < 16)
                commands = [dict(op='open',path=f'{i}.{key}'),dict(op='save',path='back.png')]
                if keep:
                    commands.append(dict(op='save',path='edit.psd'))
                run(folder,commands)
                if keep:
                    restored = PSDImage.open(folder/'edit.psd')
                    assert restored.color_mode == 1 and planes(restored)==planes(ref),(i,key,'reopened layers')
                    reopened += 1
                path = folder/'back.png'
            rgba = Image.open(path).convert('RGBA')
            actual = rgba.convert('RGBa')
            want = target
            expected = straight
            if key.endswith('tif') and not layers and not alpha:
                expected = Image.alpha_composite(Image.new('RGBA',original.size,'white'),original)
                want = expected.convert('RGBa')
            # Compare straight bytes before any premultiplication. Hidden color
            # at zero coverage is checked independently in retained planes.
            assert rgba.size == expected.size and rgba.getchannel('A').tobytes() == expected.getchannel('A').tobytes(), (i,key,'alpha')
            visible = expected.getchannel('A').point(lambda a: 255 if a else 0)
            diff = ImageChops.difference(rgba.convert('RGB'),expected.convert('RGB'))
            assert not ImageChops.multiply(diff,visible.convert('RGB')).getbbox(), (i,key,'straight RGB')
            delta = max(b for _,b in ImageChops.difference(actual,want).getextrema())
            assert delta<=1,(i,key,delta)
            total += 1
            exact += delta==0
    print(f'{len(jobs)} grayscale TIFF workflows, {total} exact visible straight RGBA, '
          f'{exact}/{total} exact premultiplied, all within one premultiplied level; '
          f'{reopened} exact layer reopens')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'tiff_gray','engine-paint')
        compare(folder)
