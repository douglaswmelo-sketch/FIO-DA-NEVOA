# O Fio da Nevoa: Vivi andando no mapa-mundi (teste). Troca o boneco do Zidane (9000) e da Dagger (9002)
# pelo modelo de campo do Vivi enquanto a historia esta nas fases 12000-12999.
import re
SRC='/mnt/user-data/uploads/FFIX - PARTE II/mod_fonte/worldmap_export.txt'
t=open(SRC,encoding='utf-8').read()
parts=re.split(r'(?m)^(?=#HW fileid )',t)
get=lambda i:[p for p in parts if p.startswith('#HW fileid %d '%i)][0]
COND='( General_ScenarioCounter >= 12000 ) && ( General_ScenarioCounter < 13000 )'
VIVI_ANIMS=['SetStandAnimation( 148 ) // Idle','SetInactiveAnimation( 912 ) // Break1',
            'SetAnimationStandSpeed( 14, 16, 18, 20 )','SetWalkAnimation( 419 ) // Run','SetRunAnimation( 419 ) // Run']
def wrap(block_lines,ind,vivi_lines):
    p=' '*ind
    return (f'{p}if ( {COND} ) {{ // O Fio da Nevoa: Vivi no mapa\n'+''.join(f'{p}    {l}\n' for l in vivi_lines)+
            f'{p}}} else {{\n'+''.join(f'{p}    {l.strip()}\n' for l in block_lines)+f'{p}}}\n')
def patch_anim_runs(s,names):
    # agrupa sequencias consecutivas de SetStand/Inactive/AnimationStandSpeed/Walk/Run do personagem
    out=[];lines=s.split('\n');i=0
    pat=re.compile(r'^(\s*)(SetStandAnimation|SetInactiveAnimation|SetAnimationStandSpeed|SetWalkAnimation|SetRunAnimation)\(.*$')
    while i<len(lines):
        m=pat.match(lines[i])
        if m and any(n in lines[i] for n in names):
            j=i;blk=[]
            while j<len(lines) and pat.match(lines[j]): blk.append(lines[j]);j+=1
            if any(n in ' '.join(blk) for n in names):
                out.append(wrap(blk,len(m.group(1)),VIVI_ANIMS).rstrip('\n'));i=j;continue
        out.append(lines[i]);i+=1
    return '\n'.join(out)
def patch_entry(s,fname,model_line,anim_ids):
    a=s.index('Function %s_Init'%fname); b=s.index('Function %s_Loop'%fname); c=s.index('#HW newfunction',b+10)
    init,loop=s[a:b],s[b:c]
    ind=re.search(r'\n(\s*)'+re.escape(model_line),init).group(1)
    init=init.replace(ind+model_line,wrap([model_line],len(ind),['SetModel( 8, 100 ) // Vivi']).rstrip('\n'),1)
    init=patch_anim_runs(init,anim_ids); loop=patch_anim_runs(loop,anim_ids)
    return s[:a]+init+loop+s[c:]
w0=patch_entry(get(9000),'World_Zidane','SetModel( 310, 100 ) // World Zidane',['( 4720 )','( 4715 )','( 4721 )'])
w2=patch_entry(get(9002),'World_Dagger','SetModel( 309, 100 ) // World Dagger',['( 6139 )','( 6141 )','( 6145 )'])
open('wm/mundo_vivi.txt','w',encoding='utf-8').write('#HW filetype WORLDSCRIPT\n\n'+w0.rstrip('\n')+'\n\n\n'+w2.rstrip('\n')+'\n')
