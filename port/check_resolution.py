"""Check ResolutionInfo and complete layer planes through both editors."""
import tempfile
from pathlib import Path
from struct import pack

from psd_tools import PSDImage

import check_image_size
import check_press_adjust
from check_fx import oracle

SOURCES = dict(alpha=None, background=144, stack=300, masked=96.5, edge=119.134, patch=0.5)


def inputs(folder):
    check_image_size.inputs(folder)
    for name, dpi in SOURCES.items():
        if dpi is None:
            continue
        file = folder/f'{name}.psd'
        src = file.read_bytes()
        assert src[26:34] == bytes(8)
        data = pack('>4sHHIIHHIHH',b'8BIM',1005,0,16,int(dpi*65536),1,1,72*65536,1,1)
        file.write_bytes(src[:30]+pack('>I',len(data))+data+src[34:])


def cases():
    size = dict(op='image.imageSize')
    for name in SOURCES:
        for params in (dict(),dict(resolution=300,resample='none',width=99),
                       dict(resolution=30000),dict(resolution=1),dict(resolution=1.3),
                       dict(resolution=119.134),dict(resolution=72,keepPrintSize=True),
                       dict(resolution=144,keepPrintSize=True,resample='bilinear'),
                       dict(resolution=300,keepPrintSize=True,width=36),
                       dict(resolution=144,keepPrintSize=True,percent=88),
                       dict(units='pt',width=26.25),dict(units='pt',height=19),
                       dict(units='pt',width=17,height=18,resolution=120),
                       dict(units='pt',width=16,percent=75)):
            yield [name],[dict(size,**params)],1
        for dpi in (96.5,144,300):
            first = dict(size,resolution=dpi,resample='none')
            for step in (dict(size,units='pt',height=18),
                         dict(size,resolution=120,keepPrintSize=True),
                         dict(op='image.canvasSize',width=89)):
                yield [name],[first,step],1


def fixture(folder):
    check_press_adjust.fixture(folder,inputs,cases,lambda i,steps:True)


def compare(folder):
    check_image_size.compare(folder, cases)
    jobs = list(cases())
    def resolution(file):
        return PSDImage.open(folder/file)._record.image_resources.get_data(1005).tobytes()
    for i, job in enumerate(jobs):
        expected = resolution(f'{i}-0.ref.psd')
        for file in (f'{i}-0.psd',f'{i}-0.import.psd',f'{i+len(jobs)}-0.ref.psd'):
            actual = resolution(file)
            assert expected == actual,(job,file,expected.hex(),actual.hex())


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
