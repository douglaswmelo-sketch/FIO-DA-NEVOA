import sys,re;sys.path.insert(0,'.')
from mkscene import vivify
# 1) fim da cena 3: em vez de ir para Alexandria, recarrega a vila com controle livre
p='mod/field_1450_mod.txt'; s=open(p,encoding='utf-8').read()
a='''        set General_FieldEntrance = 501 // O Fio da Nevoa: Cena 4
        Field( 1810 ) // A. Castle/Kitchen'''
assert s.count(a)==1
s=s.replace(a,'''        set General_FieldEntrance = 0 // O Fio da Nevoa: vila livre antes de partir
        Field( 1450 ) // Mage Village/Entrance''')
# 2) saida da vila: pergunta se quer partir
a='''Function Region6_Range
    ifnot ( IsMovementEnabled ) {
        return
    }
'''
assert s.count(a)==1
s=s.replace(a,a+'''    if ( General_ScenarioCounter == 12000 ) {
        // O FIO DA NEVOA: partir da vila
        set VAR_GlobBool_158 = 0
        DisableMove(  )
        DisableMenu(  )
        SetTriangleFlagMask( 127 )
        WindowSync( 0, 128, 484 ) // Partir agora? Sim / Nao
        if ( GetDialogChoice == 0 ) {
            if ( VAR_GlobUInt8_17 == 255 ) {
                set AngleOfVector(( GetScreenCalculatedX - 160 ), ( GetScreenCalculatedY - 112 ))
            }
            CalculateScreenPosition( 250 ) // Player Character
            FadeFilter( 6, 64, VAR_GlobUInt8_17, 255, 255, 255 )
            Wait( 70 )
            set VAR_GlobBool_167 = 1
            RunSoundCode( 265, 65535 ) // Stop Current Music
            set General_ScenarioCounter = 12005 // viagem (provisorio: vai direto para Alexandria)
            set General_FieldEntrance = 501
            Field( 1810 ) // A. Castle/Kitchen
        } else {
            RunScriptSync( 2, 12, 43 ) // Vivi volta para dentro da vila
            set VAR_GlobBool_158 = 1
            EnableMove(  )
            EnableMenu(  )
            SetTriangleFlagMask( 255 )
        }
        return
    }
''')
open(p,'w',encoding='utf-8').write(s)
# 3) Vivi como personagem controlado em todos os mapas da vila
for f in range(1450,1462):
    src=f'mod/field_{f}_mod.txt'
    try: t=open(src,encoding='utf-8').read()
    except FileNotFoundError: t=open(f'fields/{f}.txt',encoding='utf-8').read()
    t,ok=vivify(t)
    print(f,ok)
    if ok: open(src,'w',encoding='utf-8').write(t)
