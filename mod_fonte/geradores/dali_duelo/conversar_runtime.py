"""Gera o comando temporário Conversar e compila os scripts de batalha de Dali."""

import argparse
import csv
import os
import re
import subprocess
from pathlib import Path


PRESET = 121
COMMAND = 121
ABILITY = 200
SCRIPT = 180
ASSEMBLY = "Memoria.Scripts.OFioDaNevoaDueloDali.dll"
MOD_FOLDER = "OFioDaNevoaDueloDali"
LANGUAGES = ("us", "uk", "jp", "gr", "fr", "it", "es")
DATA = Path("StreamingAssets/Data")
SOURCES = ("ConversarScript.cs", "ZeroRestraintScript.cs")


def _active_layers(game: Path) -> tuple[Path, ...]:
    ini = (game / "Memoria.ini").read_text(encoding="utf-8-sig")
    match = re.search(r"(?m)^FolderNames\s*=\s*(.+)$", ini)
    if match is None:
        raise ValueError("Memoria.ini não informa FolderNames")
    names = next(csv.reader([match.group(1)], skipinitialspace=True))
    own_folder = (game / MOD_FOLDER).resolve()
    folders = ((game / name.strip()).resolve() for name in names)
    return (*(folder for folder in folders if folder != own_folder), game)


def _content(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def _rows(content: str):
    for line in content.splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            yield tuple(value.strip() for value in line.split(";"))


def _check_ids(layers: tuple[Path, ...]) -> Path:
    for root in layers:
        characters = root / DATA / "Characters"
        for name, reserved in (("Commands.csv", COMMAND), ("CommandSets.csv", PRESET)):
            table = characters / name
            if table.is_file():
                content = _content(table)
                ids = (int(row[0]) if "#! IncludeId" in content else number
                       for number, row in enumerate(_rows(content)))
                if reserved in ids:
                    raise ValueError(f"ID {reserved} já usado em {table}")
        action_path = root / DATA / "Battle" / "Actions.csv"
        if action_path.is_file() and any(int(row[1]) == ABILITY for row in _rows(_content(action_path))):
            raise ValueError(f"Ação {ABILITY} já usada em {action_path}")

    relative = DATA / "Characters" / "Abilities" / "Vivi.csv"
    for layer in layers:
        existing = layer / relative
        if existing.is_file():
            return existing
    raise FileNotFoundError(relative)


def _compile(package: Path, game: Path) -> Path:
    compiler = (Path(os.environ.get("WINDIR", r"C:\Windows")) / "Microsoft.NET" /
                "Framework64" / "v4.0.30319" / "csc.exe")
    if not compiler.is_file():
        raise FileNotFoundError(f"C# compiler não encontrado em {compiler}")
    managed = game / "x64" / "FF9_Data" / "Managed"
    target = package / "StreamingAssets" / "Scripts" / ASSEMBLY
    target.parent.mkdir(parents=True, exist_ok=True)
    references = ("mscorlib.dll", "System.dll", "System.Core.dll", "Assembly-CSharp.dll", "UnityEngine.dll")
    sources = [Path(__file__).resolve().with_name(name) for name in SOURCES]
    args = [
        str(compiler), "/nologo", "/noconfig", "/nostdlib", "/target:library", "/optimize+",
        "/out:" + str(target),
        *("/reference:" + str(managed / dll) for dll in references),
        *(str(source) for source in sources),
    ]
    subprocess.run(args, check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return target


def write_duel_runtime(package: Path, game: Path) -> tuple[Path, ...]:
    game, package = game.resolve(), package.resolve()
    if package.is_relative_to(game):
        raise ValueError("Monte o complemento em uma pasta de trabalho fora do jogo")
    deck = _check_ids(_active_layers(game))
    assembly = _compile(package, game)
    characters = package / DATA / "Characters"
    actions = package / DATA / "Battle" / "Actions.csv"
    commands = characters / "Commands.csv"
    command_sets = characters / "CommandSets.csv"
    abilities = characters / "Abilities" / f"{PRESET}.csv"
    tables = {
        actions: ("#! IncludeCastingTitleType\n"
                  f"Talk;{ABILITY};None(0);SingleEnemy(2);0;0;0;0;199;10;{SCRIPT};0;0;0;68;0;0;0;255\n"),
        commands: f"#! IncludeId\n{COMMAND};0;{ABILITY};;# Conversar\n",
        command_sets: (f"#! IncludeId\n#! IncludeFullSet\n"
                       f"{PRESET};1;4;22;{COMMAND};14;7;1;4;23;{COMMAND};14;7;# Vivi em Dali\n"),
    }
    for path, content in tables.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    abilities.parent.mkdir(parents=True, exist_ok=True)
    abilities.write_bytes(deck.read_bytes())

    localized = []
    for language in LANGUAGES:
        pt = language == "us"
        label = "Conversar" if pt else "Talk"
        help_text = "Fale com a Unidade Zero." if pt else "Speak to Unit Zero."
        folder = package / "FF9_Data" / "embeddedasset" / "text" / language
        for relative, identifier, content in (
            ("command/com_name.mes", COMMAND, label), ("command/com_help.mes", COMMAND, help_text),
            ("ability/aa_name.mes", ABILITY, label), ("ability/aa_help.mes", ABILITY, help_text),
        ):
            path = folder / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"[TXID={identifier}]{content}[ENDN]", encoding="utf-8")
            localized.append(path)
    return assembly, *tables, abilities, *localized


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("game", type=Path)
    args = parser.parse_args()
    paths = write_duel_runtime(args.package, args.game)
    print(f"{len(paths)} arquivos do comando e do duelo.")
