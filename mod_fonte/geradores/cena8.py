# ATENCAO: script historico (cenas 8-9). Ja aplicado; os mapas foram editados depois a mao.
# Nao rodar de novo sem revisar, ele sobrescreve mod/field_300, 307, 308 e 2150.
raise SystemExit("cena8.py ja aplicado")
import sys, re, json
sys.path.insert(0, '.')
from mkscene import *

M = json.load(open('models.json'))
EIKO = dict(name='Eiko', model=M['Eiko']['model'], anims=tuple(M['Eiko']['anims']), size=M['Eiko']['size'], head=M['Eiko']['head'])
SOLD = M['SouthGate Soldier']
KNIGHT = dict(name='Cavaleiro', model='169, 75', anims=(2547, 2546, 2546, 2546, 2546), size='32, 32, 45', head='96, 1')
GLIN = dict(name='Glin', model='662, 61', anims=(148, 571, 419, 917, 918), size='20, 30, 44', head='65, 57')

def face(a, b):
    return f'        TimedTurnEx( {a}, AngleOfVector(( GetEntryPosX({b}) - GetEntryPosX({a}) ), ( GetEntryPosY({b}) - GetEntryPosY({a}) )), 16 )\n'

def say(e, tid, c=''):
    return f'        WindowSyncEx( {e}, 0, 128, {tid} ) // {c}\n'

def nar(tid, c=''):
    return f'        WindowSync( 0, 16, {tid} ) // {c}\n'

def W(n):
    return f'        Wait( {n} )\n'

def walkfn(name, tag, x, z):
    return f'''#HW newfunction {tag}
Function {name}_{tag}
    InitWalk(  )
    Walk( {x}, {z} )
    return
'''

def with_pos(entry_txt, posmap):
    """troca as 3 linhas de posicao por um bloco que depende da entrada"""
    pat = re.compile(r'    set VAR_GlobInt16_0 = \d+\n    set VAR_GlobInt16_4 = \d+\n    set VAR_GlobInt16_6 = \d+\n')
    blk = ''
    first = True
    for ent, (x, z, a) in posmap.items():
        blk += f'    {"if" if first else "} else { if"} ( General_FieldEntrance == {ent} ) {{\n' if False else ''
    # versao simples: if/else encadeado
    items = list(posmap.items())
    blk = ''
    for i, (ent, (x, z, a)) in enumerate(items):
        kw = 'if' if i == 0 else '} else {\n    if'
        blk += f'    {kw} ( General_FieldEntrance == {ent} ) {{\n        set VAR_GlobInt16_0 = {u16(x)}\n        set VAR_GlobInt16_4 = {u16(z)}\n        set VAR_GlobInt16_6 = {a}\n'
    blk += '    }\n' + '    }\n' * (len(items) - 1)
    return pat.sub(lambda m: blk, entry_txt, count=1)

def add_fns(entry_txt, fns):
    return entry_txt.rstrip('\n') + '\n\n\n' + '\n\n'.join(f.rstrip('\n') for f in fns) + '\n'

ZID2VIVI = {200: (148, 'Idle'), 25: (571, 'Walk'), 38: (419, 'Run'), 40: (917, 'Turn_L'), 41: (918, 'Turn_R'), 55: (912, 'Break1')}

def vivify(src):
    """Faz o personagem controlado (entrada PC0 Zidane) usar o modelo e animacoes do Vivi."""
    m = re.search(r'#HW newentry PC0\n(?:.*\n)*?(?=#HW newentry |\Z)', src)
    if not m or 'SetModel( 98, 93 )' not in m.group(0):
        return src, False
    e = m.group(0)
    e = e.replace('SetModel( 98, 93 ) // Zidane', 'SetModel( 8, 61 ) // Vivi (O Fio da Nevoa)')
    def anim(mm):
        a = int(mm.group(2))
        if a in ZID2VIVI:
            return f'{mm.group(1)}{ZID2VIVI[a][0]} ) // {ZID2VIVI[a][1]}'
        return mm.group(0)
    e = re.sub(r'(Set(?:Stand|Walk|Run|Left|Right|Inactive)Animation\( )(\d+) \)(?: // \S+)?', anim, e)
    e = re.sub(r'RunModelCode\( (1[678]), (25|38), ', lambda mm: f'RunModelCode( {mm.group(1)}, {ZID2VIVI[int(mm.group(2))][0]}, ', e)
    e = e.replace('SetObjectLogicalSize( 20, 24, 40 )', 'SetObjectLogicalSize( 20, 30, 44 )')
    e = e.replace('SetHeadFocusMask( 97, 61 )', 'SetHeadFocusMask( 65, 57 )')
    return src[:m.start()] + e + src[m.end():], True

out = {}

# ---------------- 2150: cena 7 termina indo para a Caverna de Gelo -------------
s = open('mod/field_2150_mod.txt', encoding='utf-8').read()
a = s.index('        SetCharacterLevel( 6, 30 )\n') + len('        SetCharacterLevel( 6, 30 )\n')
b = s.index('        while ( 1 ) {\n            Wait( 1 )\n        }\n', a) + len('        while ( 1 ) {\n            Wait( 1 )\n        }\n')
s = s[:a] + '        Wait( 20 )\n' + fadeout_go(300, 507, 'Ice Cavern/Entrance (O Fio da Nevoa cena 8)') + s[b:]
open('mod/field_2150_mod.txt', 'w', encoding='utf-8').write(s)

# ---------------- 300: cena 8a, entrada da caverna -------------
src = open('fields/300.txt', encoding='utf-8').read()
V, Q, E = 13, 14, 15
ents = [
    add_fns(actor_vivi(V, -112, 5650, 0), [walkfn('Vivi', 20, -170, 6650)]),
    add_fns(actor(Q, QUINA['name'], QUINA['model'], QUINA['anims'], QUINA['size'], QUINA['head'], -220, 5450, 0), [walkfn('Quina', 20, -320, 6450)]),
    add_fns(actor(E, EIKO['name'], EIKO['model'], EIKO['anims'], EIKO['size'], EIKO['head'], 0, 5450, 0), [walkfn('Eiko', 20, -20, 6500)]),
]
init = f'        InitObject( {V}, 0 ) // Vivi\n        InitObject( {Q}, 0 ) // Quina\n        InitObject( {E}, 0 ) // Eiko\n' + music(60)
loop = (W(20) + f'        RunScriptAsync( 2, {Q}, 20 )\n        RunScriptAsync( 2, {E}, 20 )\n        RunScriptSync( 2, {V}, 20 ) // entram\n' + W(20)
        + say(V, 110, 'Vivi: Foi aqui que eu quase congelei') + W(5)
        + face(E, V) + say(E, 111, 'Eiko: Carregar os outros') + W(10)
        + say(V, 112, 'Vivi: ...Faz.') + W(15)
        + face(Q, V) + say(Q, 113, 'Quina: comida congelada') + W(10)
        + say(E, 114, 'Eiko: o cristal brilha mais forte') + W(10)
        + say(V, 115, 'Vivi: Vamos.') + W(10)
        + fadeout_go(300, 0, 'Ice Cavern/Entrance (agora com controle)'))
s300 = inject(src, 507, init, loop, ents)
s300, ok = vivify(s300)
out[300] = s300

# ---------------- 307: atalho para a cena 8b no salao da cascata -------------
src = open('fields/307.txt', encoding='utf-8').read()
old = '    if ( General_ScenarioCounter == 2510 ) {\n'
r = src.index('Function Region10_Range\n'); i = src.index(old, r)
src = src[:i] + '    if ( ( General_ScenarioCounter == 2510 ) || ( General_ScenarioCounter == 12000 ) ) {\n' + src[i+len(old):]
old = '        set General_FieldEntrance = 7\n        Field( 308 ) // Ice Cavern/Waterfall\n'
assert src.count(old) == 1
src = src.replace(old, '        set General_FieldEntrance = 7\n        if ( General_ScenarioCounter == 12000 ) {\n            set General_FieldEntrance = 508 // O Fio da Nevoa cena 8b\n        }\n        Field( 308 ) // Ice Cavern/Waterfall\n')
out[307] = src

# ---------------- 308: cenas 8b (508), 8c + 9 (509) -------------
src = open('fields/308.txt', encoding='utf-8').read()
V, Q, E, K, S1, S2, G = 4, 5, 6, 7, 8, 9, 10
vivi = with_pos(actor_vivi(V, 0, 0, 0), {508: (-490, 4190, 228), 509: (300, 2350, 128)})
vivi = add_fns(vivi, [walkfn('Vivi', 20, 230, 2450),
    '''#HW newfunction 21
Function Vivi_21
    RunAnimation( 3974 ) // Utu_1 (cai de joelhos)
    WaitAnimation(  )
    SetStandAnimation( 3981 ) // Utu_3
    RunAnimation( 3981 )
    return
''', '''#HW newfunction 22
Function Vivi_22
    SetStandAnimation( 148 ) // Idle
    RunAnimation( 148 )
    return
''', walkfn('Vivi', 23, 480, 2500), '#HW newfunction 18\nFunction Vivi_18\n    return\n'])
quina = with_pos(actor(Q, QUINA['name'], QUINA['model'], QUINA['anims'], QUINA['size'], QUINA['head'], 0, 0, 0), {508: (-620, 4400, 228), 509: (120, 2600, 128)})
quina = add_fns(quina, [walkfn('Quina', 20, 60, 2680)])
eiko = with_pos(actor(E, EIKO['name'], EIKO['model'], EIKO['anims'], EIKO['size'], EIKO['head'], 0, 0, 0), {508: (-380, 4420, 228), 509: (420, 2650, 128)})
eiko = add_fns(eiko, [walkfn('Eiko', 20, 380, 2700)])
knight = actor(K, KNIGHT['name'], KNIGHT['model'], KNIGHT['anims'], KNIGHT['size'], KNIGHT['head'], 435, 1804, 0)
knight = knight.replace('    SetWalkSpeed( 20 )\n', '    SetWalkSpeed( 20 )\n    SetModelColor( 255, 70, 70, 96 ) // armadura escura\n')
sold1 = actor(S1, 'Soldado1', SOLD['model'], tuple(SOLD['anims']), SOLD['size'], SOLD['head'], 250, 1750, 0)
sold2 = actor(S2, 'Soldado2', SOLD['model'], tuple(SOLD['anims']), SOLD['size'], SOLD['head'], 620, 1950, 0)
sold1 = add_fns(sold1, [walkfn('Soldado1', 20, 300, 2050)])
glin = actor(G, 'Glin', GLIN['model'], GLIN['anims'], GLIN['size'], GLIN['head'], 560, 2150, 192)
glin = glin.replace('    SetWalkSpeed( 20 )\n', '    SetWalkSpeed( 20 )\n    SetAnimationSpeed( 0 ) // congelado\n    StopTextureAnimation( 255, 2 )\n    SetModelColor( 255, 70, 96, 160 ) // gelo\n')
thaw = '#HW newfunction 21\nFunction Glin_21\n'
for r, g, b in [(80, 104, 156), (90, 110, 150), (100, 116, 146), (110, 120, 140), (118, 124, 134), (128, 128, 128)]:
    thaw += f'    SetModelColor( 255, {r}, {g}, {b} )\n    Wait( 6 )\n'
thaw += '    SetAnimationSpeed( 16 )\n    EnableTextureAnimation( 255, 2 )\n    return\n'
glin = add_fns(glin, [thaw])
ents = [vivi, quina, eiko, knight, sold1, sold2, glin]

init508 = ''.join(f'        InitObject( {i}, 0 ) // {n}\n' for i, n in [(V, 'Vivi'), (Q, 'Quina'), (E, 'Eiko'), (K, 'Cavaleiro Sem Rosto'), (S1, 'Soldado'), (S2, 'Soldado')]) + music(60)
loop508 = (W(15) + f'        RunScriptAsync( 2, {Q}, 20 )\n        RunScriptAsync( 2, {E}, 20 )\n        RunScriptSync( 2, {V}, 20 ) // entram\n' + W(10)
    + face(K, V) + face(S1, V) + face(S2, V) + W(10)
    + f'        RunScriptSync( 2, {S1}, 20 )\n'
    + say(S1, 116, 'Soldado: propriedade do Duque') + W(5)
    + face(E, S1) + say(E, 117, 'Eiko: Propriedade?') + W(10)
    + say(K, 118, 'Cavaleiro: Eliminar obstaculos') + W(5)
    + say(V, 119, 'Vivi: Essa voz... mago negro?') + W(10)
    + '''        RunSoundCode( 265, 65535 ) // Stop Current Music
        set VAR_GlobBool_167 = 0
        set General_FieldEntrance = 509
        Battle( 1, 21 ) // Cavaleiro Sem Rosto (provisorio: Valsa Negra 1 + Sealion)
        set VAR_GlobBool_167 = 1
        RunSoundCode( 265, 65535 ) // Stop Current Music
        set General_FieldEntrance = 509
        Field( 308 ) // volta para a cena 8c
''')
init509 = ''.join(f'        InitObject( {i}, 0 ) // {n}\n' for i, n in [(V, 'Vivi'), (Q, 'Quina'), (E, 'Eiko'), (G, 'Glin')]) + music(60)
WHITE_OUT = '''        CalculateScreenPosition( 250 ) // Player Character
        FadeFilter( 6, 16, VAR_GlobUInt8_17, 255, 255, 255 )
        Wait( 20 )
'''
WHITE_IN = '''        CalculateScreenPosition( 250 ) // Player Character
        FadeFilter( 7, 24, VAR_GlobUInt8_17, 0, 0, 0 )
        Wait( 26 )
'''
loop509 = (W(20) + nar(120, 'O Cavaleiro recua') + W(10)
    + face(E, G) + say(E, 121, 'Eiko: o fragmento, no gelo!') + W(5)
    + f'        RunScriptSync( 2, {V}, 23 ) // Vivi vai ate o gelo\n' + face(V, G) + W(15)
    + WHITE_OUT + nar(122, 'Kuja 1') + nar(123, 'Kuja 2') + W(20) + nar(124, 'Kuja: Um ano basta.') + W(10) + WHITE_IN
    + f'        RunScriptSync( 2, {V}, 21 ) // de joelhos\n' + W(10)
    + say(V, 125, 'Vivi: Um ano... basta?') + W(10)
    + say(V, 126, 'Vivi: como se nao fosse nada') + W(10)
    + face(E, V) + say(E, 127, 'Eiko: Voce esta bem?') + W(10)
    + f'        RunScriptSync( 2, {V}, 22 ) // levanta\n'
    + say(V, 128, 'Vivi: nao estou travando mais') + W(20)
    + face(Q, G) + say(Q, 129, 'Quina: alguem dentro do gelo') + W(5)
    + face(E, G) + say(E, 130, 'Eiko: um mago branco?') + W(10)
    + say(V, 131, 'Vivi: ele esta preso') + W(5)
    + say(V, 132, 'Vivi: o fragmento brilha pra ele') + W(10)
    + nar(133, 'O gelo racha') + W(5)
    + f'        RunScriptSync( 2, {G}, 21 ) // Glin descongela\n' + W(20)
    + say(G, 134, 'Glin: ...Quente.') + W(15)
    + face(G, V) + say(G, 135, 'Glin: Voces sao pessoas?') + W(10)
    + say(V, 136, 'Vivi: Eu sou o Vivi') + W(5)
    + say(G, 137, 'Glin: Nomes') + say(G, 138, 'Glin: so lembro do frio') + W(15)
    + say(E, 139, 'Eiko: G-L-I-N no chapeu') + W(5)
    + say(V, 140, 'Vivi: Glin. Acho que e voce.') + W(10)
    + say(G, 141, 'Glin: Eu gosto. Obrigado, Vivi.') + W(15)
    + say(E, 142, 'Eiko: mesmo brilho do fragmento') + W(10)
    + say(V, 143, 'Vivi: quer vir com a gente?') + W(5)
    + say(G, 144, 'Glin: Quero aprender tudo') + W(5)
    + face(Q, G) + say(Q, 145, 'Quina: Neve. Nao e comida.') + W(30)
    + '''        SetCharacterData( 11, 1, 10, 5, 12 ) // Glin usa a vaga do Blank
        SetRow( 11, 0 )
        SetName( 11, 159 ) // "Glin"
        set VAR_GlobBool_147 = AddParty(11) // Glin entra no grupo
        SetCharacterLevel( 11, 30 )
''' + nar(160, 'Glin entrou para o grupo!') + W(20)
    # ---- Cena 9: a escolha ----
    + face(E, V) + say(E, 146, 'Eiko: o fragmento funciona') + W(5)
    + face(Q, V) + say(Q, 147, 'Quina: salva o Vivi primeiro') + W(10)
    + say(E, 148, 'Eiko: para salvar todos precisamos de quase todos') + say(E, 149, 'Eiko: o Duque esta pegando antes') + W(10)
    + face(V, E) + say(V, 150, 'Vivi: Entao a gente pega primeiro.') + W(10)
    + say(E, 151, 'Eiko: pode nao sobrar pra voce') + W(20)
    + say(V, 152, 'Vivi: amigos demais pararem') + W(10)
    + say(V, 153, 'Vivi: nao quero viver muito sabendo') + W(15)
    + say(V, 154, 'Vivi: Ou todos nos temos um futuro...') + W(30)
    + say(G, 155, 'Glin: Futuro...') + W(20)
    + nar(156, 'O cristal aponta para varias direcoes') + W(30)
    + '''        if ( VAR_GlobUInt8_17 == 255 ) {
            set AngleOfVector(( GetScreenCalculatedX - 160 ), ( GetScreenCalculatedY - 112 ))
        }
        CalculateScreenPosition( 250 ) // Player Character
        FadeFilter( 6, 64, VAR_GlobUInt8_17, 255, 255, 255 )
        Wait( 70 )
''' + nar(157, 'Fim do Ato 1') + W(20) + nar(158, 'Continua...') + W(30)
    + '        set General_ScenarioCounter = 12010 // cena 8 concluida, nao repete\n'
    + '''        set General_FieldEntrance = 0
        Field( 311 ) // Ice Cavern/Exit, jogador livre para testar o Glin
''')
s308 = inject(src, 508, init508, loop508, [])
s308 = inject(s308, 509, init509, loop509, ents)
s308, ok = vivify(s308)
out[308] = s308

# ---------------- demais mapas da caverna: Vivi como personagem controlado -------------
for f in [301, 302, 303, 304, 305, 306, 309, 310, 311, 312]:
    t, ok = vivify(open(f'fields/{f}.txt', encoding='utf-8').read())
    if ok:
        out[f] = t
    else:
        print('sem PC0 Zidane:', f)
t, ok = vivify(out[307]); out[307] = t

for f, t in out.items():
    open(f'mod/field_{f}_mod.txt', 'w', encoding='utf-8').write(t)
print(sorted(out))
