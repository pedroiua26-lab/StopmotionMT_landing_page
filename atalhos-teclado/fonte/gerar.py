#!/usr/bin/env python3
"""Gera as imagens de atalhos do teclado (PNG A4, 300 dpi) com o Chrome.

python3 gerar.py            todos os idiomas da pasta textos/
python3 gerar.py pt-br en   só estes idiomas

Os textos ficam em textos/<idioma>.json; cores e tamanhos, em CSS e CSS_PB.
Veja LEIA-ME.md."""
import base64, html, json, pathlib, re, shutil, subprocess, sys, tempfile
AQUI = pathlib.Path(__file__).resolve().parent
SAIDA = AQUI.parent
IC = json.loads((AQUI / 'icones_app.json').read_text())
LOGO = base64.b64encode((SAIDA.parent / 'images/favicon-144x144.png').read_bytes()).decode()
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

def ic(n, s=88, extra=''):
    return f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" style="{extra}"><path d="{IC[n]}"/></svg>'
def tx(t, s=34):
    return f'<b style="font-size:{s}px">{t}</b>'

def icones(t, modo):
    """O desenho de cada tecla."""
    d = {'num': '', '*': ic('undo'), 'bs': ic('delete'), '1': ic('back'), '2': ic('next'), '3': ic('live'),
         'enter': ic('record', 190), '0': ic('play', 100), '.': ic('hide')}
    if modo == 'animacao':
        return d | {'/': ic('camera'), '7': ic('theaters', 88, 'transform:rotate(90deg)'), '8': ic('timer'),
                    '9': ic('copy'), '4': ic('flip'), '5': tx('🧅', 70), '6': ic('grid'),
                    '−': tx(t['botao_fps'] + ' −', 42), '+': tx(t['botao_fps'] + ' +', 42)}
    return d | {'/': ic('animation'), '7': tx('M', 70) + '<i></i>' + ic('auto', 76), '8': ic('zoom'),
                '9': ic('focus'), '4': f'<span class="wb">{ic("lock", 46)}{tx(t["botao_wb"], 38)}</span>',
                '5': tx(t['botao_iso'], 54), '6': tx(t['botao_vel'], 46) + '<i></i>' + ic('exposure', 66),
                '−': tx('−', 70), '+': tx('+', 70)}

ORDEM = ['num', '/', '*', 'bs', '7', '8', '9', '−', '4', '5', '6', '+', '1', '2', '3', 'enter', '0', '.']
MUDA = set('/789456+−')  # teclas que mudam conforme o modo

CSS = '''
*{box-sizing:border-box;margin:0}
body{width:1240px;height:1754px;background:#0a0a0a;color:#f0ede8;font-family:'Instrument Sans',sans-serif;padding:64px 56px 48px;display:flex;flex-direction:column;-webkit-print-color-adjust:exact}
header{display:flex;align-items:flex-end;justify-content:space-between;margin-bottom:40px}
h1{font:400 92px/1 'DM Serif Display',serif;letter-spacing:-.01em}
h1 em{color:#f5d800}
.sub{font-size:27px;color:#aaa;margin-top:18px}
.marca{display:flex;align-items:center;gap:16px;font-size:25px;font-weight:600;white-space:nowrap}
.marca img{width:92px}
.grid{flex:1;min-height:0;display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:repeat(5,minmax(0,1fr));gap:12px}
.k{--c:#f5d800;background:#1c1700;border:2px solid #4d4100;border-bottom:8px solid #342c00;border-radius:20px;padding:15px 16px 13px;display:flex;flex-direction:column;min-width:0;min-height:0}
.k.igual{--c:#ff8f3c;background:#1f1107;border-color:#56300f;border-bottom-color:#3a200a}
.k.num{--c:#777;background:#111;border-color:#262626;border-bottom-color:#1b1b1b}
.top{display:flex;justify-content:space-between;align-items:flex-start;height:92px;flex:none}
.t{font:500 44px/1 'DM Mono',monospace;color:var(--c)}
.t.w{font-size:25px}
.i{display:flex;align-items:center;height:88px;color:#f0ede8}
.i svg{fill:#f0ede8;display:block}.i i{width:12px}
.wb{display:flex;flex-direction:column;align-items:center;line-height:1}
.n{font-size:29px;font-weight:600;line-height:1.1;margin-top:auto}
.d{font-size:21px;line-height:1.25;color:#bdb8ae;margin-top:5px}
.h{font-size:21px;line-height:1.25;color:#f5d800;margin-top:6px}
.h b,.leg b{font:500 17px/1 'DM Mono',monospace;background:#f5d800;color:#000;border-radius:5px;padding:2px 7px;white-space:nowrap}
.enter{grid-row:span 2}.enter .i{position:absolute;inset:0;height:auto;justify-content:center;padding-bottom:70px}.enter{position:relative}
.zero{grid-column:span 2}
kbd{font:500 23px 'DM Mono',monospace;color:#f5d800;border:1px solid #4d4100;background:#1c1700;border-radius:6px;padding:0 9px}
.leg{display:flex;justify-content:space-between;margin-top:32px;font-size:22px;color:#bdb8ae}
.leg span{display:flex;align-items:center;gap:11px}
.leg s{width:24px;height:24px;border-radius:6px;background:#f5d800}.leg s.o{background:#ff8f3c}
'''

# Versão para imprimir: fundo branco, só preto e cinza.
CSS_PB = '''
body{background:#fff;color:#000}
h1 em,.t,.k,.k.igual,.k.num{color:#000}
.sub,.d,.leg{color:#222}
.k{--c:#000;background:#e4e4e4;border-color:#000;border-bottom-color:#000}
.k.igual{--c:#000;background:#fff;border-color:#000;border-bottom-color:#000}
.k.num{--c:#555;background:#fff;border:2px dashed #888}
.i{color:#000}.i svg{fill:#000}
.h{color:#000;font-weight:600}
.h b,.leg b{background:#000;color:#fff}
kbd{color:#000;background:#fff;border-color:#000}
.leg s,.leg s.o{border:2px solid #000;background:#e4e4e4}.leg s.o{background:#fff}
.marca img,.i b{filter:grayscale(1)}
'''

def pagina(t, modo, pb=False):
    teclas = {**t['teclas_iguais'], **t['teclas_' + modo]}
    desenho = icones(t, modo)
    rotulo = {'bs': t['tecla_backspace'], 'enter': t['tecla_enter'], 'num': t['tecla_num']}
    troca = t['troca'].replace('{/}', '<kbd>/</kbd>')
    # Com {} em "modo", o nome do modo entra ali (inglês: "{} Mode"); sem {}, vem depois.
    titulo = (t['modo'] if '{}' in t['modo'] else t['modo'] + ' {}').replace('{}', f'<em>{t[modo]}</em>')
    cel = ''
    for k in ORDEM:
        i = desenho[k]
        n, d, h = (teclas[k][c].replace('\n', '<br>') for c in ('nome', 'detalhe', 'segurar'))
        cls = 'num' if k == 'num' else '' if k in MUDA else 'igual'
        cls += {'enter': ' enter', '0': ' zero'}.get(k, '')
        r = rotulo.get(k, k)
        cel += (f'<div class="k {cls}"><div class="top"><span class="t {"w" if len(r) > 1 else ""}">{r}</span>'
                f'<span class="i">{i}</span></div><div class="n">{n}</div>'
                + (f'<div class="d">{d}</div>' if d else '')
                + (f'<div class="h"><b>{t["etiqueta_segurar"]}</b> {h}</div>' if h else '') + '</div>')
    return f'''<!DOCTYPE html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:wght@400;500&family=Instrument+Sans:wght@400;500;600&display=block" rel="stylesheet">
<style>{CSS}{CSS_PB if pb else ''}</style><body><header><div><h1>{titulo}</h1><p class="sub">{t["titulo"]} · {troca}</p></div>
<div class="marca">Stop Motion MT<img src="data:image/png;base64,{LOGO}"></div></header>
<div class="grid">{cel}</div>
<div class="leg"><span><b>{t["etiqueta_segurar"]}</b>{t["legenda_segurar"]}</span><span><s></s>{t["legenda_muda"]}</span><span><s class="o"></s>{t["legenda_igual"]}</span></div>
<script>document.fonts.ready.then(()=>{{const r=[];document.querySelectorAll('.k').forEach(k=>{{if(k.scrollHeight>k.clientHeight||k.scrollWidth>k.clientWidth)r.push(k.innerText)}});
const p=document.body;if(p.scrollHeight>1754)r.push('pagina '+p.scrollHeight);
const hs=new Set([...document.querySelectorAll('.k:not(.enter)')].map(k=>Math.round(k.offsetHeight)));
p.dataset.check=JSON.stringify({{estouro:r,alturas:[...hs],fontes:[...document.fonts].filter(f=>f.status=='loaded').length}})}})</script></body>'''

def faltando(t, base, onde=''):
    """Textos que existem no português e faltam neste idioma."""
    f = []
    for k, v in base.items():
        if k not in t:
            f.append(onde + k)
        elif isinstance(v, dict):
            f += faltando(t[k], v, f'{onde}{k} > ')
    return f

def gerar(t, modo, pb):
    """Cria uma imagem. Devolve os problemas encontrados."""
    nome = t['arquivo_' + modo] + (t['arquivo_imprimir'] if pb else '') + '.png'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / 'p.html').write_text(pagina(t, modo, pb), encoding='utf-8')
        base = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={tmp}/u',
                '--window-size=1240,1754', '--virtual-time-budget=8000']
        url = (tmp / 'p.html').as_uri()
        dom = subprocess.run(base + ['--dump-dom', url], capture_output=True, text=True, timeout=60).stdout
        m = re.search(r'data-check="([^"]*)"', dom)
        c = json.loads(html.unescape(m.group(1))) if m else {'fontes': 0}
        if c['fontes'] < 5:
            return nome, ['NÃO GERADA: as letras do site não carregaram. Confira a internet e tente de novo.']
        subprocess.run(base + ['--force-device-scale-factor=2', f'--screenshot={tmp}/p.png', url],
                       check=True, capture_output=True, timeout=60)
        shutil.copyfile(tmp / 'p.png', SAIDA / nome)
    return nome, ['texto não coube: ' + ' '.join(e.split()) for e in c['estouro']]

def main():
    if not pathlib.Path(CHROME).exists():
        sys.exit('Este gerador precisa do Google Chrome instalado.')
    existentes = sorted(p.stem for p in (AQUI / 'textos').glob('*.json'))
    pedidos = sys.argv[1:] or existentes
    if errados := [p for p in pedidos if p not in existentes]:
        sys.exit(f'Idioma sem arquivo em textos/: {", ".join(errados)}. Existentes: {", ".join(existentes)}')
    ler = lambda l: json.loads((AQUI / 'textos' / f'{l}.json').read_text(encoding='utf-8'))
    ruim, usados = False, {}
    for lang in existentes:  # dois idiomas com o mesmo nome de arquivo se apagariam
        t = ler(lang)
        for c in ('arquivo_animacao', 'arquivo_fotografia'):
            if t.get(c) in usados:
                sys.exit(f'{lang} e {usados[t[c]]} usam o mesmo nome de arquivo: {t[c]}')
            if c in t:
                usados[t[c]] = lang
    for lang in pedidos:
        t = ler(lang)
        if f := faltando(t, ler('pt-br')):
            print(f'✗ {lang}: faltam textos: {", ".join(f)}')
            ruim = True
            continue
        for modo in ('animacao', 'fotografia'):
            for pb in (False, True):
                nome, avisos = gerar(t, modo, pb)
                print('✗' if avisos else '✓', nome)
                for a in avisos:
                    print('   ', a)
                ruim = ruim or bool(avisos)
    sys.exit(1 if ruim else 0)

if __name__ == '__main__':
    main()
