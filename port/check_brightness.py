"""Direct Brightness/Contrast: modern and legacy on RGB, CMYK and masks."""
from pathlib import Path
import tempfile

import check_ink_adjust
import check_pixel_adjust
import check_press_adjust
from check_fx import oracle


def inputs(folder):
    check_pixel_adjust.inputs(folder)
    for name in ('opaque','alpha','stack'):
        (folder/f'{name}.psd').rename(folder/f'rgb-{name}.psd')
    check_ink_adjust.inputs(folder)


def cases():
    rect = dict(op='select.rect',x=7,y=3,width=52,height=41)
    ellipse = dict(rect,ellipse=True,antiAlias=True)
    for legacy,settings in [
        (False,[(0,0),(0,100),(25,30),(-61,-37),(90.3,-12.7),(109.5,50),
                (127,33),(-134,49),(150,-50),(-150,100),(145,-48)]),
        (True,[(40,30),(-23,-26),(13.5,-7.3),(0,99),(0,100),(4,-50),(-115,100)])]:
        for brightness,contrast in settings:
            a = dict(op='image.adjustments.brightnessContrast',brightness=brightness,
                     contrast=contrast,legacy=legacy)
            for prefix,k in [('rgb-',2),('',3)]:
                for name in ('opaque','alpha','stack'):
                    for steps in ([a],[ellipse,a],[a,a],
                                  [dict(a,target=dict(color=k))],
                                  [ellipse,dict(a,target=dict(colors=[0,k]))],
                                  [dict(op='channel.target',colors=[1,k]),a]):
                        yield [prefix+name],steps,1
            for name in ('mask3','mask4'):
                for steps in ([dict(a,target='mask')],[ellipse,dict(a,target='mask')]):
                    yield [name],steps,1


def fixture(folder):
    check_press_adjust.fixture(folder,inputs,cases)


def compare(folder):
    check_press_adjust.compare(folder,cases)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'split','engine-paint')
        compare(folder)
