"""Monta o mod do retrato do Glin para uma instalação Steam com Memoria."""

import argparse
import struct
from pathlib import Path


MOD_NAME = "OFioDaNevoaRetratoGlin"
GLIN_SERIAL = 119
BLANK_SERIAL = 16
BLANK_SLOT = 10
BLANK_FORMULA = "(1500 <= ScenarioCounter && ScenarioCounter < 1600) ? 17 : 16"
ATLAS_SHEET = """\
:format=40000
:texture=face atlas.png
:size=132x190
:append=true
face_glin;0;0;132;190;0.5;0.5
"""
MOD_DESCRIPTION = """\
<Mod>
    <Name>O Fio da Névoa - Retrato do Glin</Name>
    <InstallationPath>OFioDaNevoaRetratoGlin</InstallationPath>
    <Description>Retrato do Glin nos menus após seu recrutamento.</Description>
</Mod>
"""


def read_rows(source: Path) -> dict[int, list[str]]:
    rows = {}
    for line in source.read_text(encoding="utf-8-sig").splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            fields = line.split(";")
            rows[int(fields[0])] = fields
    return rows


def portrait_png(path: Path) -> bytes:
    data = path.read_bytes()
    if (len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n"
            or data[12:16] != b"IHDR"
            or struct.unpack_from(">IIBB", data, 16) != (132, 190, 8, 6)):
        raise ValueError(f"{path}: esperado PNG de 132 × 190 px em RGBA de 8 bits")
    return data


def build(game: Path, portrait: Path, output: Path) -> Path:
    png = portrait_png(portrait)
    game_data = game / "StreamingAssets" / "Data" / "Characters"
    char_rows = read_rows(game_data / "CharacterParameters.csv")
    if char_rows[BLANK_SLOT][6] != BLANK_FORMULA:
        raise ValueError("A regra do Blank no CharacterParameters.csv difere da base do Memoria")

    battle_file = game_data / "BattleParameters.csv"
    battle_rows = read_rows(battle_file)
    if GLIN_SERIAL in battle_rows or battle_rows[BLANK_SERIAL][1] != "face11":
        raise ValueError("O serial novo está ocupado ou a linha de batalha do Blank foi alterada")
    if "#! IncludeWeaponSound" not in battle_file.read_text(encoding="utf-8-sig").splitlines():
        raise ValueError("Formato inesperado para BattleParameters.csv")

    # O evento de recrutamento usa o slot 10 no cenário do mod (12000+).
    # Os capítulos originais mantêm a regra para as duas variantes do Blank.
    char_patch = (
        "#! AppendMode:BattleParameterFormula\n"
        f"{BLANK_SLOT};(ScenarioCounter >= 12000) ? {GLIN_SERIAL} : ({BLANK_FORMULA})\n"
    )
    battle_row = battle_rows[BLANK_SERIAL].copy()
    battle_row[0:2] = [str(GLIN_SERIAL), "face_glin"]
    if battle_row[-1].startswith("#"):
        battle_row[-1] = "# Glin"
    battle_patch = "#! IncludeWeaponSound\n" + ";".join(battle_row) + "\n"

    mod = output / MOD_NAME
    data = mod / "StreamingAssets" / "Data" / "Characters"
    atlas = mod / "FF9_Data" / "EmbeddedAsset" / "ui" / "atlas"
    data.mkdir(parents=True, exist_ok=True)
    atlas.mkdir(parents=True, exist_ok=True)
    (atlas / "face atlas.png").write_bytes(png)
    (atlas / "face atlas.png.tpsheet").write_text(ATLAS_SHEET, encoding="utf-8")
    (data / "CharacterParameters.csv").write_text(char_patch, encoding="utf-8")
    (data / "BattleParameters.csv").write_text(battle_patch, encoding="utf-8")
    (mod / "ModDescription.xml").write_text(MOD_DESCRIPTION, encoding="utf-8")
    return mod


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jogo", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    parser.add_argument("--retrato", type=Path, default=(
        Path(__file__).resolve().parents[2] / "artes" / "glin" / "glin_rosto_menu_132x190.png"
    ))
    args = parser.parse_args()
    print(build(args.jogo, args.retrato, args.saida))


if __name__ == "__main__":
    main()
