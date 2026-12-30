"""Compare legacy ABR tips and paint strokes against the pinned PhotoCraft reader."""
from pathlib import Path
from struct import pack
import json
import subprocess
import tempfile

from check_fx import binary, oracle
import check_rgb_fill


def record(kind, body):
    return pack('>HI', kind, len(body)) + body


def sample(version, w, h, depth, rle, smooth, name):
    text = (name+'\0').encode('utf-16-be')
    head = pack('>IH', 0, 17)
    if version == 2:
        head += pack('>I', len(text)//2) + text
    head += pack('>B8xiiiiHB', smooth, -5, -2, h-5, w-2, depth, rle)
    rows = []
    for y in range(h):
        row = bytes((x*37+17*y)%256 for x in range(w*depth//8))
        if rle:
            if y % 3 == 1:
                row = b''.join(bytes([257-len(block), 127]) if len(block)>1 else b'\0\x7f'
                               for x in range(0,len(row),128) for block in [row[x:x+128]])
            else:
                row = b''.join(bytes([len(row[x:x+128])-1])+row[x:x+128] for x in range(0,len(row),128))
        rows.append(row)
    if rle:
        head += b''.join(pack('>H', len(row)) for row in rows)
    return record(2,head+b''.join(rows)+(bytes(3) if depth==16 else b''))


def sources(folder):
    for version in (1, 2):
        parts = [record(1,pack('>IHHHhH',0,*args)) for args in
                 [(0,0,0,-32,0),(1,7,81,28,49),(19,22,36,-61,100),(65535,43,300,189,120)]]
        parts += [record(9,b''),record(1,b'bad'),record(2,b'bad')]
        for depth in (8,16):
            for rle in (False,True):
                for smooth in (True,False):
                    for w,h in ((7,11),(16,6)):
                        parts.append(sample(version,w,h,depth,rle,smooth,
                                            '  Ink 🖌 筆  ' if w==7 else ''))
        parts.append(sample(version,2501,2,16,True,True,'Wide'))
        parts.append(pack('>HI',1,100))
        (folder/f'v{version}.abr').write_bytes(pack('>HH',version,len(parts))+b''.join(parts))


def settings(folder):
    result = []
    for path in sorted(folder.glob('*.abr')):
        ref = json.loads(path.with_suffix('.reference').read_text())
        proc = subprocess.run([binary,'--abr',path],capture_output=True,check=True)
        assert b'Skipped 4 records' in proc.stderr and b'Reduced tips' in proc.stderr
        actual = [json.loads(s) for s in proc.stdout.splitlines()]
        assert len(actual) == len(ref) == 21
        for p,q in zip(actual,ref):
            assert p['name'] == q['name'], (p['name'],q['name'])
            for k,v in q['brush'].items():
                a = p['brush'][k]
                assert a == v or (isinstance(v,float) and abs(a-v)<1e-6), (p['name'],k)
            result.append((p['brush'],q['brush']))
    return result


def cases(pairs,side):
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    for pair in pairs:
        b = pair[side]
        cmd = dict(op='paint.stroke',brush=b,points=[[27.25,23.75]],color='#128bb4',seed=17)
        if b['size']>100:
            cmd['size'] = 25
        yield ['alpha'],[cmd],1
        drag = dict(cmd,points=[[7,9],[19,37],[49,7],[65,26]],flow=.7,opacity=.83)
        yield ['alpha'],[drag],1
        yield ['alpha'],[select,dict(drag,erase=True,size=13)],1


def fixture(folder):
    pairs = settings(folder)
    check_rgb_fill.fixture(folder,lambda: cases(pairs,0))
    path = folder/'cases.json'
    jobs = json.loads(path.read_text())
    for i,(files,steps,_) in enumerate(cases(pairs,1)):
        jobs[i] = [files,steps]
    path.write_text(json.dumps(jobs))


def compare(folder):
    pairs = settings(folder)
    check_rgb_fill.compare(folder,lambda: cases(pairs,0))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        sources(folder)
        oracle(folder,'abr','engine-paint')
        strokes = folder/'strokes'
        strokes.mkdir()
        for path in list(folder.glob('*.abr'))+list(folder.glob('*.reference')):
            path.rename(strokes/path.name)
        fixture(strokes)
        oracle(strokes,'split','engine-paint')
        compare(strokes)
