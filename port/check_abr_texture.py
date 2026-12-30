"""Compare ABR pattern planes, texture controls and painted PSDs with pinned PhotoCraft."""
import json
from pathlib import Path
from struct import pack
import subprocess
import tempfile

from check_abr_modern import cases, obj, sample, section, unicode, validate, word, key
from check_fx import binary, oracle
import check_rgb_fill


def pattern(ident,name,mode,depth,w,h,rle=False,inset=False,alpha=False):
    header = pack('>IIHH',1,mode,h,w)+unicode(name)+bytes([len(ident)])+ident
    if mode == 2:
        header += bytes((17*i+23)%256 for i in range(768))+bytes(4)
    channels = {3:3,4:4,9:3}.get(mode,1)
    body = pack('>iiiiI',-4,5,h-4,w+5,24)
    for j in range(26):
        if j >= channels and not (alpha and j == 25):
            body += word(0)
            continue
        dx,dy = (1+j%2,1) if inset else (0,0)
        rows = []
        for y in range(dy,h):
            row = b''
            for x in range(dx,w):
                v = (x*4733+y*9137+j*31901)%65536
                row += pack('>f',(v-1000)/61000) if depth==32 else pack('>H',v) if depth==16 else bytes([v>>8])
            if rle:
                row = b''.join(bytes([len(row[x:x+128])-1])+row[x:x+128] for x in range(0,len(row),128))
            rows.append(row)
        data = b''.join(rows)
        if rle:
            data = b''.join(pack('>H',len(row)) for row in rows)+data
        plane = pack('>IiiiiHB',depth,dy-4,dx+5,h-4,w+5,depth,rle)+data
        body += word(1)+word(len(plane))+plane
    record = header+word(3)+word(len(body))+body
    return word(len(record))+record+bytes((-len(record))%4)


def preset(name,ident,lookup,idx):
    tip = ('computedBrush',dict(Dmtr=17,Hrdn=41,Spcn=19)) if idx%2==0 else (
        'sampledBrush',dict(sampledData='dots',Dmtr=18,Spcn=21))
    pat = ('Ptrn',{'Idnt':ident,'Nm  ':lookup})
    mask = ['Mltp','Ovrl','Sbtr','Drkn','CDdg','CBrn','linearBurn','hardMix','linearHeight','Hght'][idx%10]
    return ('brushPreset',{'Nm  ':name,'Brsh':tip,'useTexture':True,'Txtr':pat,'TxtC':bool(idx%2),
        'InvT':bool(idx%3),'textureScale':973 if idx%5==0 else 128,'textureBrightness':23,
        'textureContrast':-12 if idx%2 else 33,'textureDepth':73,
        'textureBlendMode':b'enum'+key('BlnM')+key(mask),'minimumDepth':12,
        'textureDepthDynamics':('brushDynamics',{'jitter':17,'bVTy':2})})


def sources(folder):
    specs = [(1,8,9,5),(3,8,8,6),(3,16,11,8),(3,32,14,9),(2,8,8,13),
             (4,8,9,6),(4,16,8,8),(4,32,8,6),(9,16,5,8),(1,32,13,8),
             (3,16,1081,5),(1,8,2,1351)]
    tiles = []
    brushes = []
    for i,(mode,depth,w,h) in enumerate(specs):
        ident = f'id-{i}'
        name = f'Ink {i} 🖌'
        tiles.append(pattern(ident.encode(),name,mode,depth,w,h,i%2==0,i%3==0,i%4==0))
        # Conflicting names prove ID priority; unknown IDs fall back to name.
        brushes.append(preset(f'By ID {i}',ident,'Ink 0 🖌',i))
        brushes.append(preset(f'By name {i}','not-present',name,i+1))
    desc = section(b'desc',word(16)+obj('null',{'Brsh':brushes}))
    samp = section(b'samp',sample(2,b'dots',11,7,8,True))
    head = pack('>HH',10,2)+samp
    tiles1 = section(b'patt',b''.join(tiles[:6]))
    tiles2 = section(b'patt',b''.join(tiles[6:]))
    (folder/'v10.abr').write_bytes(head+desc+tiles1+tiles2)
    (folder/'ordered.abr').write_bytes(head+tiles2+tiles1+desc)
    # A bad block is discarded as a unit. A later valid block must survive.
    small = section(b'desc',word(16)+obj('null',{'Brsh':[brushes[0],brushes[14],preset('Missing','','',1)]}))
    (folder/'broken.abr').write_bytes(head+section(b'patt',tiles[0]+word(64)+b'bad')+tiles2+small)


def settings(folder):
    pairs = []
    for path in sorted(folder.glob('*.abr')):
        ref = json.loads(path.with_suffix('.reference').read_text())
        proc = subprocess.run([binary,'--abr',path],capture_output=True,check=True)
        actual = [json.loads(s) for s in proc.stdout.splitlines()]
        assert len(actual)==len(ref)==(3 if path.stem=='broken' else 24)
        for p,q in zip(actual,ref):
            assert p['name']==q['name']
            a,b = [x['brush']['texture']['pattern'] for x in (p,q)]
            assert a.get('tile')==b.get('tile'), (path.stem,p['name'])
            if path.stem!='broken' or p['name']=='By ID 7':
                assert a.get('tile')
            else:
                assert not a.get('tile')
            validate({k:v for k,v in p['brush']['texture'].items() if k!='pattern'},
                     q['brush']['texture'],p['name'])
            pairs.append((p,q))
    assert len(pairs)==75
    return pairs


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
