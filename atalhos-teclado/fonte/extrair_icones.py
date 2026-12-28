# Refaz icones_app.json a partir da fonte de ícones do Flutter. Só é preciso se o app
# trocar o ícone de um botão: mude o código em C (ver icons.dart do Flutter).
# Precisa de: pip install fonttools
import json,sys,os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
f=TTFont(os.path.expanduser('~/development/flutter/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf'))
gs=f.getGlyphSet();cm=f.getBestCmap();u=f['head'].unitsPerEm;asc=f['hhea'].ascent
C=dict(flip=0xe29a,grid=0xe2e9,theaters=0xe655,timer=0xe662,copy=0xe190,delete=0xe1b9,undo=0xe68c,live=0xe5bd,back=0xe15e,next=0xe15f,play=0xe4cb,hide=0xe6be,focus=0xe14b,zoom=0xe6fd,camera=0xe4b6,animation=0xe086,record=0xe265,auto=0xe2f5,exposure=0xe24a,lock=0xe3ae)
o={}
for k,c in C.items():
    p=SVGPathPen(gs,lambda v:f'{v:.2f}'.rstrip('0').rstrip('.'));s=24/u
    gs[cm[c]].draw(TransformPen(p,(s,0,0,-s,0,asc*s)));o[k]=p.getCommands()
print(u,asc,file=sys.stderr);json.dump(o,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'icones_app.json'),'w'),indent=0)
