"""Exercise tiled and separate-plane RGB8 TIFF against libtiff and PhotoCraft."""
import itertools
import json
import random
import statistics
import struct
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

from PIL import Image
from check_fx import binary, oracle
from check_layer_warp import run
from check_tiff_channels import cases, check_planes
from psd_tools import PSDImage


def entries(data):
    assert data[:4] == b'MM\0*'
    pos, = struct.unpack_from('>I', data, 4)
    count, = struct.unpack_from('>H', data, pos)
    return {struct.unpack_from('>H', data, p)[0]: p for p in range(pos+2,pos+2+12*count,12)}


def restore_layers(path, original):
    # tiffcp repacks the preview but drops Photoshop's private resources.
    data = bytearray(path.read_bytes())
    fields = {tag:data[p:p+12] for tag,p in entries(data).items()}
    for tag in (34377,37724):
        p = entries(original)[tag]
        size,offset = struct.unpack_from('>II',original,p+4)
        fields[tag] = original[p:p+8]+struct.pack('>I',len(data))
        data.extend(original[offset:offset+size])
        if len(data)%2:
            data.append(0)
    struct.pack_into('>I',data,4,len(data))
    data.extend(struct.pack('>H',len(fields)))
    data.extend(b''.join(fields[k] for k in sorted(fields)))
    data.extend(bytes(4))
    path.write_bytes(data)


def fixture(folder):
    inputs = []
    for mode in ('RGB', 'RGBA'):
        size = (137, 99)
        image = Image.frombytes(mode, size, random.Random(932).randbytes(137*99*len(mode)))
        image.save(folder/f'{mode}.png')
        image.save(folder/'src.tif')
        for (layout, flags), codec, order in itertools.product(
            [('tile', '-t -w 64 -l 32 -p contig'),
             ('plane', '-s -r 19 -p separate'),
             ('both', '-t -w 64 -l 32 -p separate')],
            ['none','packbits','lzw','lzw:2','zip','zip:2'], ['B','L']):
            name = f'{mode}-{layout}-{codec.replace(":", "_")}-{order}.tif'
            subprocess.run(['tiffcp', '-'+order, *flags.split(), '-c', codec, 'src.tif', name],
                           cwd=folder, check=True)
            with Image.open(folder/name) as src:
                assert src.tag_v2[284] == (1 if layout == 'tile' else 2)
                assert (324 in src.tag_v2) == (layout != 'plane')
                assert src.tag_v2.get(317,1) == (2 if ':' in codec else 1)
            inputs.append(name)
    steps,_,_ = list(cases())[16]
    run(folder,[dict(op='add_layer',name='Top'),*steps,
                dict(op='save',path='original.tif',tiff_layers=True,tiff_transparency=True)])
    for layout in ('contig','separate'):
        name = f'inks-{layout}.tif'
        subprocess.run(['tiffcp','-B','-t','-w','48','-l','48','-p',layout,'-c','zip:2',
                        'original.tif',name],cwd=folder,check=True)
        restore_layers(folder/name,(folder/'original.tif').read_bytes())
        inputs.append(name)
    (folder/'inputs.txt').write_text('\n'.join(inputs))


def reject_invalid(folder):
    original = (folder/'RGB-both-none-B.tif').read_bytes()
    fields = entries(original)
    (folder/'invalid.json').write_text('{"commands":[{"op":"open","path":"broken.tif"}]}')
    for tag,offset,pattern,value in [
        (322,8,'I',0), (323,8,'I',0), (284,8,'H',3),
        (324,4,'I',1), (325,4,'I',1), (324,8,'I',0xffffffff),
        (325,8,'I',0xffffffff), (324,0,'H',273),
    ]:
        bad = bytearray(original)
        struct.pack_into('>'+pattern,bad,fields[tag]+offset,value)
        (folder/'broken.tif').write_bytes(bad)
        result = subprocess.run([binary,'--script','invalid.json'],cwd=folder,capture_output=True)
        assert result.returncode == 1 and b'unsupported TIFF' in result.stderr+result.stdout, tag
    print('Rejected eight invalid TIFF block directories')


def compare(folder):
    reject_invalid(folder)
    names = (folder/'inputs.txt').read_text().splitlines()
    for name in names:
        if name.startswith('inks-'):
            listing, = run(folder,[dict(op='open',path=name),dict(op='channel.list'),
                                  dict(op='save',path='back.tif',tiff_layers=True,tiff_transparency=True),
                                  dict(op='save',path='stack.psd')])
            assert len(PSDImage.open(folder/'stack.psd')) == 2
            assert listing['quickMask'] and listing['alpha'][0]['spot']
            raw = (folder/(name+'.plates')).read_bytes()
            for output in ('original.tif','back.tif'):
                check_planes(folder/output,listing,raw,True)
            continue
        expected = Image.open(folder/(name.split('-')[0]+'.png')).convert('RGBA')
        run(folder,[dict(op='open',path=name),dict(op='save',path=name+'.png'),
                    dict(op='load',path=name),dict(op='save',path='loaded.png')])
        image = Image.open(folder/(name+'.png')).convert('RGBA')
        assert image.size == expected.size
        pixels = image.convert('RGBa').tobytes()
        assert pixels == expected.convert('RGBa').tobytes(), (name,'libtiff source')
        assert pixels == (folder/(name+'.rgba')).read_bytes(), (name,'PhotoCraft')
        assert pixels == Image.open(folder/'loaded.png').convert('RGBa').tobytes(), (name,'load')
    print(f'{len(names)} TIFF block workflows: {len(names)-2} exact open/load previews and two layered plate exchanges')


def bench(folder):
    image = Image.linear_gradient('L').resize((2048,2048)).convert('RGB')
    image.save(folder/'base.tif')
    subprocess.run('tiffcp -t -w 16 -l 16 -p separate -c lzw:2 base.tif small.tif'.split(),
                   cwd=folder,check=True)
    job = dict(commands=[dict(op='open',path='small.tif'),
                         dict(op='save',path='out.tif',tiff_transparency=False)])
    (folder/'bench.json').write_text(json.dumps(job))
    elapsed = []
    for _ in range(6):
        start = perf_counter()
        subprocess.run([binary,'--script','bench.json'],cwd=folder,check=True)
        elapsed.append((perf_counter()-start)*1000)
    assert Image.open(folder/'out.tif').tobytes() == image.tobytes()
    print(f'49,152 planar LZW tiles, median open + raw save: {statistics.median(elapsed[1:]):.1f} ms')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'tiff_blocks','engine-core')
        compare(folder)
        bench(folder)
