"""Gera as cenas com o modelo de campo próprio de Glin."""

import argparse
import re
import shutil
import subprocess
from pathlib import Path


MODELO_GLIN = 14950
NOME_GLIN = 'GEO_MAIN_F0_GLIN'
SOURCE_MODEL = 'SetModel( 662, 61 )'
EVENTS = Path('StreamingAssets/assets/resources/commonasset/eventengine/eventbinary/field')
IDIOMAS = ('us', 'uk', 'jp', 'gr', 'fr', 'it', 'es')
FONTES = {
    'fecho-producao/build-01/campos_conferidos.txt': (401, 2850),
    'revisita-campanha/build-03/checked_campos.txt': (1451,),
    'restante-historia/build-02/checked_campos.txt': (1652,),
    'auditoria-arte/build-01/checked_campos.txt': (255,),
    'fim-ato3/build-01/checked_campos.txt': (158,),
    'dali-ancora/build-02/checked_campos.txt': (257, 308, 400, 752),
    'dali-resgate/build-01/checked_campos.txt': (405,),
    'resgate-iifa/build-01/checked_campos.txt': (1650, 1651),
    'resgate-burmecia/build-01/checked_campos.txt': (750,),
}


def campos_do_arquivo(origem: Path) -> dict[int, str]:
    linhas = origem.read_text(encoding='utf-8-sig')
    secoes = re.split(r'(?m)(?=^#HW fileid )', linhas)
    return {int(secao.split()[2]): secao for secao in secoes if secao.startswith('#HW fileid ')}


def compilar_campos(work: Path, game: Path, hades: Path, out: Path, pacote: Path) -> None:
    out.mkdir(parents=True, exist_ok=False)
    cfg = work / 'fecho-producao/build-01'
    for nome in ('ScriptAPI.txt', 'HadesWorkshop.conf'):
        shutil.copyfile(cfg / nome, out / nome)
    campos = {}
    for origem, numeros in FONTES.items():
        secoes = campos_do_arquivo(work / origem)
        for campo in numeros:
            secao = secoes[campo]
            if secao.count(SOURCE_MODEL) != 1:
                raise ValueError(f'Esperava encontrar uma única chamada ao modelo de Glin no campo {campo}.')
            campos[campo] = secao.replace(SOURCE_MODEL, f'SetModel( {MODELO_GLIN}, 61 )')
    comandos = [
        'config exit_on_stop true', 'config error_stop true', 'config warning_stop false',
        'config steam_language_save 127', f'open "{(game / "FF9_Launcher.exe").as_posix()}"', 'load field',
    ]
    for campo, secao in campos.items():
        texto = out / f'campo-{campo}.txt'
        texto.write_text('#HW filetype FIELDSCRIPT\n\n' + secao, encoding='utf-8')
        comandos.append(f'import script "{texto.as_posix()}"')
    conferidos = out / 'campos_conferidos.txt'
    comandos += [f'export script field "{conferidos.as_posix()}" {" ".join(map(str, campos))}',
                 f'save steam "{pacote.as_posix()}" asset field', 'exit', '']
    (out / 'commands.txt').write_text('\n'.join(comandos), encoding='utf-8')
    subprocess.run([str(hades), '-i', 'commands.txt', '-o', 'hades.log'], cwd=out, check=True, timeout=160)
    relidos = campos_do_arquivo(conferidos)
    if relidos.keys() != campos.keys() or any(secao.count(f'SetModel( {MODELO_GLIN}, 61 )') != 1 for secao in relidos.values()):
        raise ValueError('O Hades não conservou o modelo de Glin em todos os campos.')
    for idioma in IDIOMAS:
        binarios = list((pacote / EVENTS / idioma).glob('*.eb.bytes'))
        if len(binarios) != len(campos):
            raise ValueError(f'O pacote de campo está incompleto em {idioma}.')
    dicionario = pacote / 'DictionaryPatch.txt'
    anterior = dicionario.read_text(encoding='utf-8-sig') if dicionario.exists() else ''
    linha = f'3DModel {MODELO_GLIN} {NOME_GLIN}'
    if linha not in anterior.splitlines():
        dicionario.write_text(anterior + ('\n' if anterior else '') + linha + '\n', encoding='utf-8')
    print(f'{len(campos)} campos confirmados em {len(IDIOMAS)} idiomas.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ('work', 'game', 'hades', 'out', 'pacote'):
        parser.add_argument('--' + flag, type=Path, required=True)
    args = parser.parse_args()
    compilar_campos(*(getattr(args, flag).resolve() for flag in ('work', 'game', 'hades', 'out', 'pacote')))
