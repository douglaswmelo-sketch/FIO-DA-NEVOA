"""Gera as duas tabelas Memoria para o primeiro feitiço de Glin."""

import argparse
from pathlib import Path


GLIN_PRESET = 120
WHITE_MAGIC_COMMAND = 19
CURE_ABILITY = 1
CURE_AP = 20
CURE_MP = 6


def _csv_rows(path: Path):
    # As colunas consultadas são ASCII. Algumas tabelas antigas têm comentários em Windows-1252.
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            yield [value.strip() for value in line.split(";")]


def verify_base_tables(game: Path) -> None:
    data = game / "StreamingAssets" / "Data"
    characters = data / "Characters"
    stock_sets = list(_csv_rows(characters / "CommandSets.csv"))
    if any(int(row[0]) == GLIN_PRESET for row in stock_sets):
        raise ValueError(f"O jogo já usa o conjunto de comandos {GLIN_PRESET}.")

    commands = {int(row[0]): row for row in _csv_rows(characters / "Commands.csv")}
    white_magic = commands[WHITE_MAGIC_COMMAND]
    if white_magic[1] != "1" or CURE_ABILITY not in map(int, white_magic[3].split(",")):
        raise ValueError("O comando de Magia Branca precisa listar a Cura nativa.")

    actions = {int(row[1]): row for row in _csv_rows(data / "Battle" / "Actions.csv")}
    cure = actions[CURE_ABILITY]
    if cure[0] != "Cure" or int(cure[16]) != CURE_MP:
        raise ValueError("A Cura esperada é o feitiço nativo Cure de 6 MP.")


def write_glin_cure(mod_root: Path) -> tuple[Path, Path]:
    characters = mod_root / "StreamingAssets" / "Data" / "Characters"
    abilities = characters / "Abilities"
    abilities.mkdir(parents=True, exist_ok=True)
    commands_path = characters / "CommandSets.csv"
    abilities_path = abilities / f"{GLIN_PRESET}.csv"
    commands = (1, 4, WHITE_MAGIC_COMMAND, 0, 14, 7)
    row = ";".join(map(str, (GLIN_PRESET, *commands, *commands)))
    commands_path.write_text(
        "#! IncludeId\n#! IncludeFullSet\n"
        "# Id;Attack;Defend;First;Second;Item;Change;TranceAttack;TranceDefend;TranceFirst;TranceSecond;TranceItem;TranceChange\n"
        f"{row};# Glin\n",
        encoding="utf-8",
    )
    abilities_path.write_text(
        f"# Id;AP\nAA:{CURE_ABILITY};{CURE_AP};# Cura\n",
        encoding="utf-8",
    )
    return commands_path, abilities_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mod_root", type=Path, help="Pasta de saída do mod Memoria")
    parser.add_argument("--game", type=Path, help="Instalação Steam para conferir o comando e a ação nativos")
    args = parser.parse_args()
    if args.game is not None:
        verify_base_tables(args.game)
    for path in write_glin_cure(args.mod_root):
        print(path)


if __name__ == "__main__":
    main()
