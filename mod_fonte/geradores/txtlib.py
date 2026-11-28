# txtlib.py (reconstruido em 28/11/2026): funcoes usadas pelos geradores para editar blocos de texto do Hades Workshop.
# Formato: "#HW universal N" / "#HW language us" (= portugues no mod) / "#HW language en" (= ingles) / texto / linha vazia.
import re
TAG=re.compile(r'\[[^\]]*\]')
def vis(s):
    """Tamanho visivel de uma linha (ignora tags [..]); tokens de nome contam ~5 letras."""
    s=re.sub(r'\[(VIVI|QUIN|ZDNE|EIKO|DGGR|STNR|FRYA|AMRT|GLIN)\]','xxxxx',s)
    return len(TAG.sub('',s))
def put(t,u,lang,value):
    """Troca o texto do ID universal u no idioma lang ('us' ou 'en') dentro do bloco t."""
    pat=re.compile(r'(#HW universal %d\n(?:#HW language \w+\n.*?\n\n)*?#HW language %s\n)(.*?)(\n\n)'%(u,lang),re.S)
    m=pat.search(t)
    if not m: raise KeyError((u,lang))
    return t[:m.start(2)]+value+t[m.end(2):]
def getblock(fid,path='scripts_originais/textos_mapas.txt'):
    """Le um bloco original (export completo de textos do Hades) pelo fileid."""
    T=open(path,encoding='utf-8').read()
    for p in re.split(r'(?m)^(?=#HW fileid )',T):
        if p.startswith('#HW fileid %d '%fid): return p
    raise KeyError(fid)
