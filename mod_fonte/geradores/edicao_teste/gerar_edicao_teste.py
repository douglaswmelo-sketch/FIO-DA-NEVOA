"""Gera o complemento da edição de teste da campanha."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


NAME = 'OFioDaNevoaEdicaoTeste'
EVENTS = Path('StreamingAssets/assets/resources/commonasset/eventengine/eventbinary/field')
DESCRIPTION = f'''<Mod>
    <Name>O Fio da Névoa - Edição de teste</Name>
    <InstallationPath>{NAME}</InstallationPath>
    <Description>Revisão de progresso, diálogos, batalhas e comércio para o teste da campanha completa.</Description>
</Mod>
'''


def source_path(work: Path, name: str) -> Path:
    tracked = Path(__file__).resolve().parents[1] / name.replace('-', '_')
    return tracked if tracked.is_dir() else work / name


def compile_fields(fields: dict[int, str], config: Path, out: Path, game: Path, hades: Path) -> None:
    from gerar_dali_resgate import prepare, read, sections
    from realce_npcs import LANGUAGES

    prepare(out, fields, ())
    for filename in ('ScriptAPI.txt', 'HadesWorkshop.conf'):
        shutil.copyfile(config / filename, out / filename)
    checked = out / 'campos_conferidos.txt'
    package = out / NAME
    commands = [
        'config exit_on_stop true', 'config error_stop true', 'config warning_stop false',
        'config steam_language_save 127', f'open "{(game / "FF9_Launcher.exe").as_posix()}"', 'load field',
        *(f'import script "{(out / f"campo-{field}.txt").as_posix()}"' for field in fields),
        f'export script field "{checked.as_posix()}" {" ".join(map(str, fields))}',
        f'save steam "{package.as_posix()}" asset field', 'exit', '',
    ]
    (out / 'commands.txt').write_text('\n'.join(commands), encoding='utf-8')
    hades_log = out / 'hades.log'
    result = subprocess.run([str(hades), '-i', 'commands.txt', '-o', hades_log.name], cwd=out,
                            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), timeout=160)
    log = read(hades_log)
    if (result.returncode or log.count('importing scripts... done') != len(fields) or
            'generating a Steam mod folder... done' not in log or sections(read(checked)).keys() != fields.keys()):
        raise RuntimeError(log)
    print(log)
    for locale in LANGUAGES:
        if len(list((package / EVENTS / locale).glob('*.eb.bytes'))) != len(fields):
            raise RuntimeError(f'Os eventos gerados estão incompletos em {locale}.')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, required=True, help='Pasta das builds anteriores')
    parser.add_argument('--game', type=Path, required=True, help='Pasta Steam do FFIX')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--hades', type=Path, required=True)
    args = parser.parse_args()
    out, game, work = args.out.resolve(), args.game.resolve(), args.work.resolve()
    if out.is_relative_to(game) or out.exists():
        raise ValueError('Use uma pasta de saída nova fora da instalação Steam.')
    sys.path[:0] = [str(source_path(work, name)) for name in ('dali-resgate', 'resgate-iifa')]
    from batalhas_loja.chefes_e_estoque import write_battles_and_shop
    from continuidade import retomar_nave
    from continuidade.revisar_dialogos import write_dialogue
    from glin.visual_glin import escrever_visual_glin
    from gerar_dali_resgate import read

    history = work / 'restante-historia/build-02'
    campaign = work / 'revisita-campanha/build-03'
    bases = {2850: history, 401: history, 402: campaign}
    fields = {
        field: patch(read(bases[field] / f'campo-{field}.txt'))
        for field, patch in retomar_nave.FIELD_PATCHES.items()
    }
    compile_fields(fields, history, out, game, args.hades.resolve(strict=True))
    package = out / NAME
    write_dialogue(game, package)
    art_source = Path(__file__).resolve().parent / 'glin/ArteBatalhaGlin.cs'
    write_battles_and_shop(package, game, NAME, glin_art_source=art_source)
    escrever_visual_glin(game, package)
    (package / 'ModDescription.xml').write_text(DESCRIPTION, encoding='utf-8')


if __name__ == '__main__':
    main()
