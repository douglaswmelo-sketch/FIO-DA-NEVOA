# Junta os mapas e textos do mod em dois arquivos para importar no Hades Workshop.
# Rodar da raiz do repositorio: python3 mod_fonte/geradores/bundle.py
import re,glob,os
B='mod_fonte/'
FIELDS=[70,2450,2451,2452,2453,2454,2455,2456,2457,2458,1462,1453,1450,1451,1452,1454,1455,1456,1457,1458,1459,1460,1461,1810,1802,1801,1809,1819,2150,1500,300,301,302,303,304,305,306,307,308,309,310,311,312]
TEXTS=[37,88,943,8,32,946]
def body(p,ft):
    t=open(p,encoding='utf-8').read()
    return t.split('#HW filetype %s'%ft,1)[1].strip('\n') if t.startswith('#HW filetype') else t.strip('\n')
extra=[int(re.search(r'(\d+)',os.path.basename(f)).group(1)) for f in glob.glob(B+'campos/field_*.txt')]
for f in sorted(set(extra)-set(FIELDS)): FIELDS.append(f)   # mapas novos entram sozinhos
open(B+'ato1_scripts.txt','w',encoding='utf-8').write('#HW filetype FIELDSCRIPT\n\n'+'\n\n\n'.join(body(B+'campos/field_%d.txt'%f,'FIELDSCRIPT') for f in FIELDS)+'\n')
open(B+'ato1_textos.txt','w',encoding='utf-8').write('#HW filetype TEXT\n\n'+'\n\n\n'.join(body(B+'textos/bloco_%d.txt'%b,'TEXT') for b in TEXTS)+'\n')
print('ok', len(FIELDS),'mapas', len(TEXTS),'blocos')
