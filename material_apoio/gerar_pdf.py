"""Gera o PDF de entrega a partir de docs/Proposta_Trabalho_Final.md (WSL + Microsoft Edge).

Uso:  uv run --no-project --with markdown python material_apoio/gerar_pdf.py [--video URL]
"""
import argparse, pathlib, re, shutil, subprocess
import markdown

RAIZ = pathlib.Path(__file__).resolve().parent
EDGE = '/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
SAIDA = RAIZ.parent / 'entrega' / 'Proposta_Boas_Praticas_Kubernetes.pdf'
CSS = '''@page{size:A4;margin:18mm 16mm;@bottom-center{content:counter(page);font:9pt "Segoe UI",sans-serif;color:#64748b}}
@page capa{@bottom-center{content:none}}
.folha-capa{page:capa;text-align:center;padding-top:55mm}
.folha-capa p{margin:0 0 14pt}
.folha-capa p:first-child{font-size:21pt;line-height:1.3;color:#1e3a8a;border-bottom:3px solid #3f51b5;padding-bottom:18pt;margin-bottom:28pt}
.folha-capa p:last-child{margin-top:45mm;background:#f5f7ff;border:1px solid #c7d2fe;border-radius:8px;padding:10pt;overflow-wrap:anywhere;font-size:9.5pt}
.indice ol{padding-left:18pt;font-size:11.5pt}
.indice ol>li{margin-top:6pt;font-weight:600}
.indice ul{list-style:none;padding-left:4pt;margin:2pt 0;font-weight:400;font-size:10pt;line-height:1.35;color:#334155}
body{font:10.5pt/1.5 "Segoe UI",sans-serif;color:#111}
h1{font-size:17pt;color:#1e3a8a;break-before:page;margin:0 0 10pt}
@page deitada{size:A4 landscape;margin:12mm}
h1.deitada{page:deitada}
h1.deitada~*{page:deitada}
h2{font-size:13pt;color:#1e3a8a;margin:16pt 0 6pt;break-after:avoid}
p,li{orphans:3;widows:3} hr{display:none}
table{width:100%;border-collapse:collapse;margin:8pt 0;font-size:9.5pt}
th,td{border:1px solid #cbd5e1;padding:4pt 6pt;text-align:left;vertical-align:top}
th{background:#eef2ff} tr{break-inside:avoid}
blockquote{margin:8pt 0;padding:4pt 10pt;border-left:3px solid #3f51b5;background:#f5f7ff}
img{max-width:100%;max-height:235mm;display:block;margin:10pt auto;break-inside:avoid}
.ref{padding-left:26pt;text-indent:-26pt;overflow-wrap:anywhere;font-size:9.5pt}
a{color:#1d4ed8}'''

def win(p):
    return subprocess.check_output(['wslpath', '-w', str(p)], text=True).strip()

arg = argparse.ArgumentParser()
arg.add_argument('--video')
video = arg.parse_args().video
texto = (RAIZ / 'docs/Proposta_Trabalho_Final.md').read_text(encoding='utf-8').replace('\r\n', '\n')
if video:
    texto = re.sub(r'(\*\*Vídeo da apresentação \(15 min\):\*\*).*', rf'\1 <{video}>', texto)
# tabelas precisam de linha em branco antes; o rótulo "Conceito" fica em linha própria
texto = re.sub(r'(?m)^([^|\n].*)\n(?=\|)', r'\1\n\n', texto)
texto = re.sub(r'(?m)^(\*\*Conceito\*\*:?)\n', r'\1\n\n', texto)
# capa e índice em blocos próprios
capa = texto[texto.index('# CAPA\n') + 7:texto.index('# ÍNDICE')].replace('---', '')
indice = texto[texto.index('# ÍNDICE') + 9:texto.index('# 1. Introdução')].replace('---', '')
texto = ('<div class="folha-capa" markdown="1">\n' + capa + '</div>\n\n<h1>Índice</h1>\n\n<div class="indice" markdown="1">\n'
         + indice + '</div>\n\n' + texto[texto.index('# 1. Introdução'):])
# organograma em página deitada
texto = re.sub(r'(?m)^(# 10\. Organograma Final)\n', r'<h1 class="deitada">10. Organograma Final</h1>\n', texto)
# capa em linhas separadas
texto = re.sub(r'(?m)^(Disciplina:.*|Integrantes:.*)$', r'\1  ', texto)

# referências: de bloco de código para parágrafos com links clicáveis
def refs(m):
    saida = []
    for r in re.split(r'(?m)^(?=\[\d+\] )', m[1]):
        if r.strip():
            r = ' '.join(r.split()).replace('<', '&lt;')
            r = re.sub(r'(https?://\S+)', r'<a href="\1">\1</a>', r)
            saida.append(f'<p class="ref">{r}</p>')
    return '\n'.join(saida)
texto = re.sub(r'(?ms)^```\n(\[1\] .*?)^```', refs, texto)

corpo = markdown.markdown(texto, extensions=['tables', 'fenced_code', 'sane_lists', 'md_in_html'])
tmp = pathlib.Path(subprocess.check_output(
    ['mktemp', '-d', '-p', '/mnt/c/Users/' + subprocess.check_output(['cmd.exe', '/c', 'echo %USERNAME%'], text=True, cwd='/mnt/c').strip() + '/AppData/Local/Temp', 'pdf.XXXX'], text=True).strip())
shutil.copytree(RAIZ / 'docs/img', tmp / 'img')
(tmp / 'doc.html').write_text(f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Boas Práticas de Kubernetes</title><style>{CSS}</style></head><body>{corpo}</body></html>', encoding='utf-8')
subprocess.run([EDGE, '--headless', '--disable-gpu', '--no-pdf-header-footer', f'--user-data-dir={win(tmp)}\\perfil',
                f'--print-to-pdf={win(tmp)}\\doc.pdf', 'file:///' + win(tmp / 'doc.html').replace('\\', '/')],
               capture_output=True, timeout=180)
shutil.copy(tmp / 'doc.pdf', SAIDA)
shutil.rmtree(tmp, ignore_errors=True)
print('PDF gerado:', SAIDA)
if not video:
    print('ATENÇÃO: falta o link do vídeo na primeira página (use --video URL).')
