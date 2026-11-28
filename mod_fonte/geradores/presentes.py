# O Fio da Nevoa: presentes de despedida na vila (bits salvos 12800+ reservados ao mod)
def gift(bit,item,qty,cmt,ind):
    p=' '*ind
    return (f"{p}if ( VARL_GenBool_{bit} == 0 ) {{ // presente de despedida: {cmt}\n"
            f"{p}    set VARL_GenBool_{bit} = 1\n"
            f"{p}    RunSoundCode3( 53248, 108, 0, -128, 125 )\n"
            f"{p}    SetTextVariable( 0, {item} )\n"
            f"{p}    AddItem( {item}, {qty} )\n"
            f"{p}    WindowSync( 7, 0, 56 ) // \"  Received Item!  \"\n"
            f"{p}}}\n")
def patch(fn,anchor,add):
    s=open(fn,encoding='utf-8').read()
    assert s.count(anchor)==1,(fn,anchor,s.count(anchor))
    if 'presente de despedida: '+add.split('presente de despedida: ')[1].split('\n')[0] in s: return
    s=s.replace(anchor,anchor+add); open(fn,'w',encoding='utf-8').write(s)
a='        WindowSync( 0, 128, 470 ) // "Black Mage No. 24 “The sun looks different to me  somehow...”"\n'
patch('mod/field_1450_mod.txt',a,gift(12800,236,3,'Nº 24, 3 Potions',8))
a='        WindowSync( 0, 128, 481 ) // "Black Mage No. 56 “The fear of death made me run away  from this village, but in the end, I realized  that this is my favorite place...”"\n'
patch('mod/field_1452_mod.txt',a,gift(12801,240,1,'Nº 56, Phoenix Down',8))
a='            WindowSync( 0, 128, 483 ) // "Black Mage No. 288 “But life goes on, even while  we try to make sense of it.”"\n'
patch('mod/field_1452_mod.txt',a,gift(12802,238,1,'Nº 288, Ether',12))
