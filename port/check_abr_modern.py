"""Read sectioned ABR presets, including a library re-exported by PhotoCraft."""
import json
from pathlib import Path
from struct import pack
import subprocess
import tempfile

import check_abr
import check_rgb_fill
from check_fx import binary, oracle


def word(n):
    return pack('>I',n)


def unicode(s):
    data = (s+'\0').encode('utf-16-be')
    return word(len(data)//2)+data


def key(s):
    return word(0 if len(s)==4 else len(s))+s.encode()


def obj(cls,fields):
    return unicode('')+key(cls)+word(len(fields))+b''.join(key(k)+value(v) for k,v in fields.items())


def value(v):
    if isinstance(v,bytes):
        return v
    if isinstance(v,bool):
        return b'bool'+bytes([v])
    if isinstance(v,int):
        return b'long'+pack('>i',v)
    if isinstance(v,float):
        return b'UntF#Prc'+pack('>d',v)
    if isinstance(v,str):
        return b'TEXT'+unicode(v)
    if isinstance(v,list):
        return b'VlLs'+word(len(v))+b''.join(map(value,v))
    return b'Objc'+obj(*v)


def section(tag,data,pad=True):
    return b'8BIM'+tag+word(len(data))+data+bytes((-len(data))%4 if pad else 0)


def sample(sub,ident,w,h,depth,rle):
    raw = check_abr.sample(1,w,h,depth,rle,True,'')[21:]
    body = bytes([len(ident)])+ident+bytes(10 if sub==1 else 264)+raw
    return word(len(body))+body+bytes((-len(body))%4)


def presets():
    a = ('computedBrush',dict(Dmtr=17.25,Hrdn=37.5,Rndn=65,Angl=-23.5,Spcn=18))
    b = ('sampledBrush',dict(sampledData='B',flipX=True,Spcn=23))
    c = ('sampledBrush',dict(sampledData='A',Dmtr=11,flipY=True,Intr=False))
    fade = ('brushDynamics',{'bVTy':1,'fStp':21,'jitter':17,'Mnm ':11})
    pressure = ('brushDynamics',dict(bVTy=2,jitter=25))
    yield {'Nm  ':'  Ink 🖌  ','Brsh':a}
    yield {'Brsh':b,'Wtdg':True,'Nose':True}
    yield {'Brsh':c,'Rpt ':True}
    yield {'Brsh':b,'useTipDynamics':True,'szVr':pressure,'angleDynamics':fade,'minimumDiameter':31,
           'roundnessDynamics':pressure,'minimumRoundness':23,'flipX':True}
    yield {'Brsh':a,'useScatter':True,'scatterDynamics':fade,'countDynamics':pressure,'Cnt ':3,'bothAxes':True}
    yield {'Brsh':a,'usePaintDynamics':True,'opVr':pressure,'prVr':fade}
    yield {'Brsh':b,'useColorDynamics':True,'H   ':27,'Brgh':35,'purity':-20,'Strt':12,'clVr':pressure}
    yield {'Brsh':a,'useBrushPose':True,'brushPoseAngle':-45,'brushPosePressure':63,'overridePosePressure':True,
           'brushPoseTiltX':65,'brushPoseTiltY':-38,'useTipDynamics':True,'brushProjection':True,'tiltScale':85}
    yield {'Brsh':b,'dualBrush':('dualBrush',{'useDualBrush':True,'Brsh':a,'Cnt ':2,'Flip':True,
           'BlnM':b'enum'+key('BlnM')+key('Ovrl'),'scatterDynamics':fade})}
    yield {'Brsh':a,'toolOptions':('PbTl',{'Opct':61,'flow':53,'usePressureOverridesSize':True,
           'smoothingValue':17,'Md  ':b'enum'+key('BlnM')+key('Mltp')})}
    yield {'Brsh':b,'toolOptions':('PbTl',dict(brushPreset=True,flow=26))}
    yield {'Brsh':('dBrush',{})}
    yield {'Brsh':('sampledBrush',dict(sampledData='missing'))}
    yield {'Brsh':a,'dualBrush':('dualBrush',{'useDualBrush':True,'Brsh':b,'Cnt ':2,'bothAxes':True})}
    yield {'Brsh':c,'dualBrush':('dualBrush',{'useDualBrush':True,'Brsh':b,'Flip':True})}
    yield {'Brsh':a,'usePaintDynamics':True,'prVr':pressure,'toolOptions':('PbTl',dict(brushPreset=True,flow=58))}


def sources(folder):
    desc = word(16)+obj('null',{'Brsh':[('brushPreset',p) for p in presets()]})
    for version in range(6,11):
        sub = 1+version%2
        tips = sample(sub,b'A',7,11,8,True)+sample(sub,b'B',16,6,16,False)
        settings = section(b'desc',desc,version!=8)
        data = section(b'samp',tips)
        order = data+settings if version%2 else settings+data
        tokens = [('preset',{}) for _ in presets()]
        tokens.insert(5,('Grup',{'Nm  ':'Pencils'}))
        tokens.insert(0,('Grup',{'Nm  ':'Sketch'}))
        tokens += [('groupEnd',{}),('groupEnd',{})]
        folders = section(b'phry',word(16)+obj('null',{'hierarchy':tokens}))
        (folder/f'v{version}.abr').write_bytes(pack('>HH',version,sub)+folders+order)
    (folder/'tips.abr').write_bytes(pack('>HH',6,1)+data)
    (folder/'broken.abr').write_bytes(pack('>HH',7,1)+section(b'desc',b'bad')+data[:-12])


def validate(actual,expected,where):
    if isinstance(actual,dict):
        for k,v in actual.items():
            if k == 'curve' and v == []:
                v = [[0.,0.],[1.,1.]]
            if v is None:
                v = dict(tip='round',size=20,overrideTiltX=False,overrideTiltY=False).get(k)
            validate(v,expected.get(k),where+'.'+k)
    elif isinstance(actual,list):
        for i,(x,y) in enumerate(zip(actual,expected,strict=True)):
            validate(x,y,where+str(i))
    else:
        assert actual == expected or (isinstance(expected,float) and abs(actual-expected)<1e-6), (where,actual,expected)


def settings(folder):
    pairs = []
    for path in sorted(folder.glob('*.abr')):
        ref = json.loads(path.with_suffix('.reference').read_text())
        proc = subprocess.run([binary,'--abr',path],capture_output=True,check=True)
        actual = [json.loads(s) for s in proc.stdout.splitlines()]
        assert len(actual) == len(ref) == {'tips':2,'broken':1}.get(path.stem,14)
        for i,(p,q) in enumerate(zip(actual,ref)):
            assert p['name']==q['name'] and p['captured']==q['captured']
            assert p['folder']==q['folder']
            assert p['mode'].replace(' ','') == q['brush']['mode']
            if path.stem not in ('tips','broken'):
                assert {'shapeDynamics','scattering','transfer','colorDynamics','dualBrush','pose','smoothing'} <= p['brush'].keys()
            validate(p['brush'],q['brush'],path.stem+':'+str(i))
            pairs.append((p,q))
    assert len(pairs)==87
    return pairs


def cases(pairs,side):
    select = dict(op='select.rect',x=7,y=8,width=57,height=32,ellipse=True,antiAlias=True)
    for pair in pairs:
        p = pair[side]
        brush = p['brush']
        mode = brush['mode'] if side else p['mode']
        cmd = dict(op='paint.stroke',brush=brush,mode=mode,points=[[27.25,23.75]],color='#1488bd',seed=37)
        yield ['alpha'],[cmd],1
        drag = dict(cmd,points=[[8,12,.19,27,33,29,0],[23,39,.72,-25,12,21,17],
                               [45,8,.95,19,-36,84,45],[45,8,.95,19,-36,84,245],[69,34,.25,34,24,38,267]])
        yield ['alpha'],[drag],1
        yield ['alpha'],[select,dict(drag,mode='Normal',erase=True,size=13)],1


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
