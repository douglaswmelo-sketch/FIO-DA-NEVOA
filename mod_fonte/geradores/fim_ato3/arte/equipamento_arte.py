"""Instala o atlas aditivo dos ícones de O Fio da Névoa em um pacote Memoria."""

import argparse
import struct
from pathlib import Path


WIDTH, HEIGHT, TILE = 512, 576, 64
ATLAS = Path("FF9_Data/EmbeddedAsset/ui/atlas/Icon Atlas.png")


def sheet_description() -> str:
    rows = [":format=40000", ":texture=Icon Atlas.png", f":size={WIDTH}x{HEIGHT}", ":append=true"]
    for i, item in enumerate(range(1400, 1436)):
        for column, color in enumerate((0, 15)):
            cell = i * 2 + column
            x, y = cell % 8 * TILE, cell // 8 * TILE
            rows.append(f"item{item}_{color:02};{x};{y};{TILE};{TILE};0.5;0.5")
    return "\n".join(rows) + "\n"


def write_equipment_art(package: Path, atlas_png: Path) -> tuple[Path, Path]:
    data = atlas_png.read_bytes()
    if (data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR"
            or struct.unpack(">IIBB", data[16:26]) != (WIDTH, HEIGHT, 8, 6)):
        raise ValueError(f"Esperado atlas PNG RGBA {WIDTH} × {HEIGHT}: {atlas_png}")
    destination = package / ATLAS
    sheet = destination.with_suffix(".png.tpsheet")
    description = sheet_description()
    if destination.exists() and destination.read_bytes() != data:
        raise ValueError(f"Já existe outro atlas no pacote: {destination}")
    if sheet.exists() and sheet.read_text(encoding="utf-8-sig") != description:
        raise ValueError(f"Já existe outra definição de atlas no pacote: {sheet}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    sheet.write_text(description, encoding="utf-8", newline="\n")
    return destination, sheet


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("atlas", type=Path)
    args = parser.parse_args()
    for output in write_equipment_art(args.package, args.atlas):
        print(output)
