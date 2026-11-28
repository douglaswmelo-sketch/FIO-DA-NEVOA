# O Fio da Nevoa: troca animacoes do Zidane pelas do Vivi nos mapas onde o jogador virou Vivi
import re,glob,json,collections
viv=collections.defaultdict(collections.Counter); zidids=set()
for f in glob.glob('fields/*.txt'):
    s=open(f,encoding='utf-8').read()
    for m in re.finditer(r'#HW newentry [^\n]*\n(.*?)(?=#HW newentry|\Z)',s,re.S):
        e=m.group(1)
        if 'SetModel( 8, ' in e:
            for i,n in re.findall(r'Animation\( (\d+)[ ,][^)]*\) // (\S+)',e): viv[n][int(i)]+=1
        elif 'SetModel( 98, ' in e:
            for i in re.findall(r'Animation\( (\d+)[ ,]',e): zidids.add(int(i))
vivids={i for n in viv for i in viv[n]}
zidids-=vivids
M={10687:(10281,'Ladder_1_1'),10685:(10279,'Ladder_1_3'),11455:(10437,'Ladder_2_1'),11453:(10435,'Ladder_2_3')}
tot=collections.Counter()
for f in sorted(glob.glob('mod/field_*_mod.txt')):
    s=open(f,encoding='utf-8').read()
    if 'Vivi (O Fio da Nevoa)' not in s: continue
    def sub(m):
        cmd,i,rest,name=m.group(1),int(m.group(2)),m.group(3),m.group(4)
        if i not in zidids: return m.group(0)
        if i in M: ni,nn=M[i]
        elif name in viv: ni,nn=viv[name].most_common(1)[0][0],name
        elif cmd=='SetLeftAnimation': ni,nn=917,'Turn_L'
        elif cmd=='SetRightAnimation': ni,nn=918,'Turn_R'
        elif cmd=='SetWalkAnimation': ni,nn=571,'Walk'
        elif cmd=='SetRunAnimation': ni,nn=419,'Run'
        elif cmd in ('RunAnimation','SetStandAnimation','SetInactiveAnimation'): ni,nn=148,'Idle'
        else: return m.group(0)
        tot[f]+=1
        return f'{cmd}( {ni}{rest}) // {nn}'
    s2=re.sub(r'(\w*Animation)\( (\d+)((?:, [^)]*)? )\) // (\S+)',sub,s)
    open(f,'w',encoding='utf-8').write(s2)
print(dict(tot))

# relatorio do que sobrou
for f in sorted(glob.glob('mod/field_*_mod.txt')):
    s=open(f,encoding='utf-8').read()
    if 'Vivi (O Fio da Nevoa)' not in s: continue
    left=[(i,n) for c,i,n in re.findall(r'(\w*Animation)\( (\d+)[ ,][^)]*\) // (\S+)',s) if int(i) in zidids]
    if left: print('SOBROU',f,left[:8])
