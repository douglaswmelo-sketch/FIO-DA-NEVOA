"""Monta a revisão da história a partir das fontes de campo da edição anterior."""

import argparse
from collections import defaultdict
import re
import shutil
import subprocess
import sys
from pathlib import Path

import ato2
import ato3
import centro
import vila_retorno


LAYER = 'OFioDaNevoaRevisaoHistoria'
HERE = Path(__file__).resolve().parent
IDIOMAS = ('us', 'uk', 'jp', 'gr', 'fr', 'it', 'es')
EVENTS = Path('StreamingAssets/assets/resources/commonasset/eventengine/eventbinary/field')
BANCO_TEXTO = Path('FF9_Data/embeddedasset/text')


def preparar_fontes(base):
    fields = {int(path.stem.split('-')[1]): path.read_text(encoding='utf-8-sig')
              for path in base.glob('field-*.txt')}
    patched = {}
    for changes in (centro.patch_fields(fields), ato2.patch_fields(fields), ato3.patch_fields(fields),
                    {number: change(fields[number]) for number, change in vila_retorno.PATCHES.items()}):
        if changes.keys() & patched.keys():
            raise ValueError('Duas revisões substituíram o mesmo campo.')
        patched.update(changes)
    patched[1451] = centro.village_ending(vila_retorno.patch_pond_gate(patched[1451]))
    if any(text == fields[number] for number, text in patched.items()):
        raise ValueError('Um campo foi selecionado sem mudança.')
    return patched


def catalogo():
    palavras = defaultdict(dict)
    colecoes = (centro.WORDS, ato2.WORDS, ato3.WORDS)
    novas = [(banco, numero, par) for grupo in colecoes
             for banco, entradas in grupo.items() for numero, par in entradas.items()]
    novas += [(banco, numero, par) for (banco, numero), par in vila_retorno.TEXTS.items()]
    novas += [(738, 409, (
        "[ZDNE]\nEu avisei que voltava pelo Kuja.\nVocês até quiseram vir comigo.",
        "[ZDNE]\nI told you I was going back for Kuja.\nSome of you even offered to come.",
    )), (738, 411, (
        "[ZDNE]\nEu achei que precisava ir só.\nVocê achou que tinha que fazer igual.",
        "[ZDNE]\nI thought I had to go alone.\nYou thought you had to do the same.",
    )), (738, 412, (
        "[ZDNE]\nTrato? Da próxima vez a gente avisa\ne deixa alguém ir junto.",
        "[ZDNE]\nDeal? Next time we let someone know\nand let them come with us.",
    ))]
    for banco, numero, par in novas:
        if numero in palavras[banco]:
            raise ValueError(f'Diálogo repetido em {banco}:{numero}')
        palavras[banco][numero] = par
    return palavras


def janela(texto):
    if '[STRT=' in texto:
        return texto
    visivel = re.sub(r'\[(?!VIVI\]|ZDNE\]|EIKO\]|QUIN\]|STNR\]|DGGR\])[^\]]*\]', '', texto)
    linhas = visivel.split('\n')
    largura = max(100, min(300, 6 * max(map(len, linhas)) + 20))
    return f'[STRT={largura},{len(linhas)}]{texto}'


def gravar_textos(camada, palavras):
    for idioma in IDIOMAS:
        indice = 0 if idioma == 'us' else 1
        for banco, linhas in palavras.items():
            texto = ''.join(f'[TXID={numero}]{janela(par[indice])}[ENDN]'
                            for numero, par in sorted(linhas.items()))
            path = camada / BANCO_TEXTO / idioma / 'field' / f'{banco}.mes'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(texto.encode('utf-8'))
        for nome, traducoes in centro.ITEM_TEXT.items():
            path = camada / BANCO_TEXTO / idioma / 'keyitem' / nome
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(f'[TXID=1014]{traducoes[indice]}[ENDN]'.encode('utf-8'))


def compilar(campos, game, hades, out, camada):
    for nome in ('ScriptAPI.txt', 'HadesWorkshop.conf'):
        origem = hades.parent / nome
        if origem.is_file():
            shutil.copyfile(origem, out / nome)
    comandos = [
        'config exit_on_stop true', 'config error_stop true', 'config warning_stop false',
        'config steam_language_save 127', f'open "{(game / "FF9_Launcher.exe").as_posix()}"',
        'load field text world',
    ]
    for numero, fonte in sorted(campos.items()):
        arquivo = out / f'field-{numero}.txt'
        arquivo.write_text(fonte, encoding='utf-8', newline='\n')
        comandos.append(f'import script "{arquivo.as_posix()}"')
    verificado = out / 'campos_verificados.txt'
    numeros = ' '.join(map(str, sorted(campos)))
    comandos += [f'export script field "{verificado.as_posix()}" {numeros}',
                 f'save steam "{camada.as_posix()}" asset field', 'exit']
    (out / 'commands.txt').write_text('\n'.join(comandos) + '\n', encoding='utf-8', newline='\n')
    subprocess.run([str(hades), '-i', 'commands.txt', '-o', 'hades.log'], cwd=out, check=True,
                   timeout=180, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if not verificado.is_file():
        raise RuntimeError((out / 'hades.log').read_text(encoding='utf-8', errors='replace'))
    check = re.findall(r'(?m)^#HW fileid (\d+)', verificado.read_text(encoding='utf-8-sig'))
    if set(map(int, check)) != campos.keys():
        raise ValueError('Os campos exportados no Hades divergem dos campos editados.')
    for idioma in IDIOMAS:
        if len(list((camada / EVENTS / idioma).glob('*.eb.bytes'))) != len(campos):
            raise ValueError(f'Export Hades incompleto em {idioma}.')


def escrever_recursos(camada, game):
    locais = (HERE / 'recursos' / 'BatalhasMudas.txt', HERE / 'recursos' / 'BatalhaVarmont.txt')
    (camada / 'BattlePatch.txt').write_bytes(b'\n'.join(path.read_bytes() for path in locais))
    (camada / 'ModDescription.xml').write_bytes(f'''<Mod>
    <Name>O Fio da Névoa - História e Quests</Name>
    <InstallationPath>{LAYER}</InstallationPath>
    <Description>Revisão da campanha, recados da Vila, carta da Mognet e Guardas das Mudas.</Description>
</Mod>
'''.encode('utf-8'))
    dir_teste = HERE.parent / 'edicao_teste'
    sys.path.insert(0, str(HERE.parent / 'resgate_iifa'))
    sys.path.insert(0, str(dir_teste))
    from batalhas_loja.chefes_e_estoque import compile_battle_names
    glin = dir_teste / 'glin'
    compile_battle_names(camada, game, LAYER, glin / 'ArteBatalhaGlin.cs', glin / 'FormaGlin.cs')


def gerar(base, steam, hades, out):
    if out.exists() or out.is_relative_to(steam):
        raise ValueError('Escolha uma pasta de trabalho nova fora da Steam.')
    out.mkdir(parents=True)
    camada = out / LAYER
    campos = preparar_fontes(base)
    compilar(campos, steam, hades, out, camada)
    gravar_textos(camada, catalogo())
    escrever_recursos(camada, steam)
    print(f'{len(campos)} campos, 7 idiomas e um complemento montado em {camada}.')


if __name__ == '__main__':
    cmd = argparse.ArgumentParser(description=__doc__)
    for flag in ('base', 'steam', 'hades', 'out'):
        cmd.add_argument('--' + flag, type=Path, required=True)
    args = cmd.parse_args()
    gerar(*(getattr(args, flag).resolve() for flag in ('base', 'steam', 'hades', 'out')))
