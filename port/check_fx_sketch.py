"""Differential Gallery fixtures: all 47 effects, including mixed stacks."""
from pathlib import Path
import tempfile

from art_catalogue import KEYS
from check_fx_art import gallery,chrome,screen,prepare,OP,CROSS,WIDE,wide_fixture
from check_fx import oracle
import check_fx_detail as detail

ARTISTIC = {
    'cutout': dict(numberOfLevels=7,edgeSimplicity=1,edgeFidelity=3),
    'neonGlow': dict(glowSize=-8,glowBrightness=28,glowColor='#f94b81'),
    'coloredPencil': dict(pencilWidth=11,strokePressure=6,paperBrightness=38),
    'dryBrush': dict(brushSize=6,brushDetail=4,texture=3),
    'filmGrain': dict(grain=8,highlightArea=11,intensity=6),
    'fresco': dict(brushSize=3,brushDetail=6,texture=2),
    'paintDaubs': dict(brushSize=19,sharpness=31,brushType='sparkle'),
    'paletteKnife': dict(strokeSize=17,strokeDetail=2,softness=7),
    'plasticWrap': dict(highlightStrength=16,detail=14,smoothness=2),
    'posterEdges': dict(edgeThickness=4,edgeIntensity=7,posterization=5),
    'roughPastels': dict(strokeLength=11,strokeDetail=7,texture='brick',scaling=87,relief=21,light='topRight',invert=True),
    'smudgeStick': dict(strokeLength=8,highlightArea=12,intensity=5),
    'sponge': dict(brushSize=4,definition=18,smoothness=4),
    'underpainting': dict(brushSize=12,textureCoverage=29,texture='sandstone',scaling=119,relief=35,light='left',invert=True),
    'watercolor': dict(brushDetail=6,shadowIntensity=6,texture=3),
}
BRUSH = {
    'accentedEdges': dict(edgeWidth=8,edgeBrightness=13,smoothness=6),
    'angledStrokes': dict(directionBalance=67,strokeLength=33,sharpness=8),
    'crosshatch': dict(strokeLength=18,sharpness=14,strength=3),
    'darkStrokes': dict(balance=7,blackIntensity=4,whiteIntensity=8),
    'inkOutlines': dict(strokeLength=18,darkIntensity=35,lightIntensity=29),
    'spatter': dict(sprayRadius=23,smoothness=2),
    'sprayedStrokes': dict(strokeLength=17,sprayRadius=15,strokeDirection='horizontal'),
    'sumiE': dict(strokeWidth=6,strokePressure=12,contrast=32),
    'glowingEdges': dict(edgeWidth=9,edgeBrightness=3,smoothness=7),
}
SETTINGS = {
    **ARTISTIC,
    **BRUSH,
    'craquelure': dict(crackSpacing=8,crackDepth=8,crackBrightness=6),
    'grain': dict(intensity=64,contrast=38,grainType='stippled'),
    'mosaicTiles': dict(tileSize=7,groutWidth=2,lightenGrout=6),
    'patchwork': dict(squareSize=7,relief=17),
    'stainedGlass': dict(cellSize=4,borderThickness=2,lightIntensity=9),
    'glass': dict(distortion=17,smoothness=7,texture='tinyLens',scaling=83,invert=True),
    'oceanRipple': dict(rippleSize=5,rippleMagnitude=20),
    'diffuseGlow': dict(graininess=9,glowAmount=13,clearAmount=6),
    'basRelief': dict(detail=9,smoothness=3,light='topRight'),
    'chalkCharcoal': dict(charcoalArea=12,chalkArea=5,strokePressure=4),
    'charcoal': dict(charcoalThickness=5,detail=2,lightDarkBalance=37),
    'graphicPen': dict(strokeLength=8,lightDarkBalance=66,strokeDirection='horizontal'),
    'notePaper': dict(imageBalance=32,graininess=12,relief=15),
    'photocopy': dict(detail=21,darkness=32),
    'plaster': dict(imageBalance=31,smoothness=4,light='bottomLeft'),
    'reticulation': dict(density=27,foregroundLevel=33,backgroundLevel=19),
    'stamp': dict(lightDarkBalance=23,smoothness=12),
    'tornEdges': dict(imageBalance=28,smoothness=7,contrast=11),
    'waterPaper': dict(fiberLength=32,brightness=44,contrast=62),
    'conteCrayon': dict(foregroundLevel=8,backgroundLevel=4,texture='brick',scaling=87,relief=15,light='right',invert=True),
    'texturizer': dict(texture='sandstone',scaling=123,relief=21,light='bottomRight',invert=True),
}
COLORS = dict(foreground='#2360ca',background='#f7bc25')


def jobs():
    yield 'pixels',[dict(op=OP,list=True)]
    yield 'cross',[dict(op='select.rect',x=13,y=7,width=269,height=263,feather=2),
                   gallery(dict(filter='cutout',params=ARTISTIC['cutout']),dict(filter='paintDaubs'))]
    for key,params in SETTINGS.items():
        first = gallery(dict(filter=key))
        effect = dict(filter=key,params=params)
        custom = gallery(effect,**COLORS)
        for src in ('pixels','object','gray'):
            yield src,[first]
        for src in ('pixels','object','masked','wide','inset','gray'):
            yield src,[custom]
        swatches = COLORS
        if key in ARTISTIC or key in BRUSH or key in ('waterPaper','texturizer','glass','oceanRipple','craquelure','mosaicTiles','patchwork'):
            swatches = {}
        elif key == 'stainedGlass':
            swatches = dict(foreground=COLORS['foreground'])
        elif key == 'diffuseGlow':
            swatches = dict(background=COLORS['background'])
        yield 'pixels',[dict(op='filter.gallery.'+key,**params,**swatches)]
        yield 'pixels',[dict(op='select.rect',x=7,y=4,width=43,height=31,feather=2),custom]
        yield 'object',[first,dict(op=detail.EDIT,params=dict(effects=[effect]))]
        yield 'object',[first,dict(op='layer.smartFilter.blendingOptions',opacity=.45,blend='multiply')]
        yield 'pixels',[custom,dict(op='filter.lastFilter')]
        yield 'pixels',[gallery(screen('line',2,12),effect,chrome(7,3),**COLORS)]
    for key,params in [
        ('neonGlow',dict(glowSize=0,glowColor=[0.1,0.85,0.24,0.7])),
        ('neonGlow',dict(glowSize=24,glowBrightness=50)),
        ('filmGrain',dict(grain=20,highlightArea=0,intensity=0)),
        ('roughPastels',dict(strokeLength=0,relief=0)),
        ('paletteKnife',dict(strokeSize=1,softness=0)),
        ('plasticWrap',dict(detail=12.5,smoothness=1.5)),
        ('smudgeStick',dict(strokeLength=0,highlightArea=20)),
        ('glowingEdges',dict(edgeWidth=1,edgeBrightness=1,smoothness=1)),
        ('glowingEdges',dict(edgeWidth=14,edgeBrightness=8,smoothness=15)),
        ('glowingEdges',dict(edgeWidth=6.5,edgeBrightness=2.5,smoothness=1.25)),
        ('sprayedStrokes',dict(strokeLength=0,strokeDirection=3,sprayRadius=0)),
        ('spatter',dict(sprayRadius=0,smoothness=12)),
        ('inkOutlines',dict(strokeLength=1,darkIntensity=0,lightIntensity=0)),
        ('crosshatch',dict(strokeLength=50,sharpness=0)),
        ('angledStrokes',dict(strokeLength=4.25,directionBalance=100)),
        ('stainedGlass',dict(cellSize=50,borderThickness=1,lightIntensity=2)),
        ('patchwork',dict(squareSize=0,relief=25)),
        ('mosaicTiles',dict(tileSize=9.5,groutWidth=1.25)),
        ('craquelure',dict(crackSpacing=2,crackDepth=10)),
        ('grain',dict(grainType=1,intensity=100,contrast=100)),
        ('glass',dict(texture='blocks',smoothness=6,scaling=151)),
        ('glass',dict(texture='canvas',smoothness=15,distortion=20)),
        ('glass',dict(texture=0,smoothness=2.75,distortion=5.5)),
        ('oceanRipple',dict(rippleSize=11.25,rippleMagnitude=15.5)),
        ('graphicPen',dict(strokeDirection=2,strokeLength=1,lightDarkBalance=92)),
        ('plaster',dict(light='TOPLEFT',smoothness=15)),
        ('texturizer',dict(texture=2,scaling=50,relief=50,light=5,invert=True)),
        ('photocopy',dict(detail=24,darkness=50)),
        ('stamp',dict(lightDarkBalance=46,smoothness=50)),
        ('waterPaper',dict(fiberLength=3,brightness=0,contrast=100)),
        ('basRelief',dict(detail=6.5,smoothness=2.25,light='right')),
    ]:
        yield 'pixels',[dict(op='filter.gallery.'+key,**params)]
        yield 'pixels',[gallery(dict(filter=key,params=params))]
    for brush in ('simple','lightRough','darkRough','wideSharp','wideBlurry','sparkle'):
        yield 'pixels',[gallery(dict(filter='paintDaubs',brushType=brush,brushSize=50,sharpness=40))]
    for key in ('texturizer','conteCrayon','roughPastels','underpainting'):
        for texture in ('brick','canvas','burlap','sandstone'):
            yield 'pixels',[gallery(dict(filter=key,texture=texture,light='left',scaling=65,invert=True))]
    for kind in ('regular','soft','sprinkles','clumped','contrasty','enlarged','stippled','horizontal','vertical','speckle'):
        yield 'pixels',[gallery(dict(filter='grain',grainType=kind,intensity=76,contrast=68),**COLORS)]
    for direction in ('vertical','leftDiagonal','rightDiagonal','horizontal'):
        yield 'pixels',[gallery(dict(filter='sprayedStrokes',strokeLength=8,strokeDirection=direction))]
        yield 'pixels',[gallery(dict(filter='graphicPen',strokeLength=10,strokeDirection=direction))]
    for key in (*ARTISTIC,*BRUSH,'craquelure','grain','mosaicTiles','patchwork','stainedGlass','glass','oceanRipple','diffuseGlow','waterPaper','photocopy','stamp','graphicPen','tornEdges','texturizer'):
        yield 'cross',[gallery(dict(filter=key,params=SETTINGS[key]))]
    for levels,simplicity,fidelity in [(2,0,1),(8,3.5,2.5),(4,5,2),(7,10,3),(5,2,1.5)]:
        cut = dict(filter='cutout',numberOfLevels=levels,edgeSimplicity=simplicity,edgeFidelity=fidelity)
        for src in ('pixels','cross'):
            yield src,[gallery(cut)]
    for src in ('cross','object'):
        cut = dict(filter='cutout',params=SETTINGS['cutout'])
        yield src,[gallery(cut,dict(filter='oceanRipple'))]
        yield src,[gallery(dict(filter='filmGrain'),cut,dict(filter='glowingEdges'))]
        yield src,[gallery(cut,dict(filter='inkOutlines'),dict(filter='cutout'))]
        yield src,[gallery(cut,dict(filter='stainedGlass'))]
    for left,right in [('cutout','photocopy'),('posterEdges','cutout'),('neonGlow','watercolor'),('filmGrain','neonGlow'),('coloredPencil','watercolor'),('dryBrush','smudgeStick'),('filmGrain','plasticWrap'),
                       ('fresco','roughPastels'),('paintDaubs','posterEdges'),('paletteKnife','sponge'),
                       ('plasticWrap','paintDaubs'),('posterEdges','dryBrush'),('roughPastels','coloredPencil'),
                       ('smudgeStick','underpainting'),('sponge','fresco'),('underpainting','filmGrain'),
                       ('watercolor','paletteKnife'),('glowingEdges','sumiE'),('angledStrokes','glowingEdges'),('crosshatch','darkStrokes'),
                       ('inkOutlines','spatter'),('sprayedStrokes','accentedEdges'),('spatter','glowingEdges'),
                       ('darkStrokes','angledStrokes'),('sumiE','grain'),('accentedEdges','inkOutlines'),
                       ('stainedGlass','patchwork'),('patchwork','stainedGlass'),('grain','craquelure'),
                       ('craquelure','mosaicTiles'),('mosaicTiles','grain'),('oceanRipple','glass'),('glass','oceanRipple'),('diffuseGlow','photocopy'),('waterPaper','texturizer'),('notePaper','photocopy'),('plaster','waterPaper'),
                       ('texturizer','graphicPen'),('charcoal','chalkCharcoal'),('tornEdges','stamp')]:
        step = gallery(dict(filter=left,params=SETTINGS[left]),dict(filter=right),**COLORS)
        yield 'object',[step]
        yield 'pixels',[step]


def fixture(folder,reuse_inputs=False):
    wide_fixture(folder,reuse_inputs)
    invalid = [gallery(dict(filter='graphicPen',strokeDirection='up')),
               gallery(dict(filter='texturizer',texture='invalid')),
               gallery(dict(filter='plaster',light=True)),dict(op='filter.gallery.waterPaper',background='#ffffff')]
    detail.fixture(folder,reuse_inputs,jobs,invalid,prepare,psd_only=('gray',))
    info, = detail.run(folder,[dict(op=OP,list=True)])
    assert sorted(f['key'] for f in info['filters']) == sorted(KEYS)


def compare(folder):
    detail.compare(folder,jobs,{'wide':(WIDE,'wide.png'),'cross':(CROSS,'cross.png'),
                   'inset':(detail.SIZE,'inset.png')},raster=('pixels','gray','cross'),
                   psd_only=('gray',),retained=lambda _: True,strict=True)
    for i,(src,steps) in enumerate(jobs()):
        if src not in ('pixels','gray','cross'):
            assert b'openShopFiltersV1' in (folder/f'{i}.psd').read_bytes(),(i,steps)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        fixture(folder)
        oracle(folder,'fx_transfer','engine-core')
        compare(folder)
