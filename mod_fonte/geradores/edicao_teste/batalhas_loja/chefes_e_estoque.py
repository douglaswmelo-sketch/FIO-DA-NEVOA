"""Prepara os nomes contextuais de chefes e a prateleira do intendente."""

import os
import subprocess
from pathlib import Path

from realce_npcs import LANGUAGES, TEXT_ROOT, _active_mods, _effective_rows, _parse_mes, _patch_file, _read


SHOP_PATCH = Path("StreamingAssets/Data/Items/ItemShopPatch.txt")
SHIP_CATALOGS = range(110, 115)
UNRECRUITED_EQUIPMENT = range(1408, 1420)

SHIP_LINES = {
    641: (
        "Intendente\nOs pares de viagem ainda estão aqui.\nPodem se preparar com calma.",
        "Quartermaster\nThe travel sets are still here.\nTake your time getting ready.",
    ),
    902: (
        "Intendente\nZidane voltou. Os pares da estrada\ncontinuam aqui, se precisarem.",
        "Quartermaster\nZidane's back. The road sets are\nstill here if you need them.",
    ),
}


def _write_ship_stock(package: Path) -> Path:
    destination = package / SHOP_PATCH
    catalogs = " ".join(map(str, SHIP_CATALOGS))
    lines = _read(destination).splitlines()
    for item in UNRECRUITED_EQUIPMENT:
        change = f"{item} Remove {catalogs}"
        if change not in lines:
            lines.append(change)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="")
    return destination


def _write_ship_text(package: Path, layers: tuple[Path, ...]) -> tuple[Path, ...]:
    written = []
    for locale in LANGUAGES:
        relative = TEXT_ROOT / locale / "field/186.mes"
        current = _effective_rows(layers, relative, SHIP_LINES.keys())
        if current.keys() != SHIP_LINES.keys():
            raise ValueError(f"As duas falas do intendente não foram encontradas em {relative}.")
        destination = package / relative
        existing = _read(destination)
        updates = {
            number: "[STRT=220,3][FLIM]" + versions[int(locale != "us")]
            for number, versions in SHIP_LINES.items()
        }
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(_patch_file(existing, _parse_mes(existing, destination), updates),
                               encoding="utf-8", newline="")
        written.append(destination)
    return tuple(written)


def compile_battle_names(package: Path, game: Path, module_name: str, glin_art_source: Path | None = None,
                         glin_shape_source: Path | None = None) -> Path:
    managed = game / "x64/FF9_Data/Managed"
    compiler = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    target = package / "StreamingAssets/Scripts" / f"Memoria.Scripts.{module_name}.dll"
    target.parent.mkdir(parents=True, exist_ok=True)
    refs = ("mscorlib.dll", "System.dll", "System.Core.dll", "Assembly-CSharp.dll", "UnityEngine.dll")
    sources = [str(Path(__file__).with_name("ApresentarChefes.cs").resolve())]
    definitions = []
    if glin_art_source is not None:
        sources.append(str(glin_art_source.resolve(strict=True)))
        definitions.append("/define:ARTE_BATALHA_GLIN")
    if glin_shape_source is not None:
        if glin_art_source is None:
            raise ValueError("A forma de Glin precisa do módulo de arte.")
        sources.append(str(glin_shape_source.resolve(strict=True)))
        definitions.append("/define:FORMA_GLIN")
    subprocess.run([
        str(compiler), "/nologo", "/noconfig", "/nostdlib", "/codepage:65001", "/target:library", "/optimize+",
        "/out:" + str(target), *("/reference:" + str(managed / name) for name in refs), *definitions, *sources,
    ], check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return target


def write_battles_and_shop(package: Path, game: Path, module_name: str,
                           glin_art_source: Path | None = None, glin_shape_source: Path | None = None) -> tuple[Path, ...]:
    package, game = package.resolve(), game.resolve()
    if package.is_relative_to(game):
        raise ValueError("Monte o complemento fora da instalação de FFIX.")
    if Path(module_name).name != module_name or not module_name:
        raise ValueError("O nome do módulo deve corresponder à pasta da camada no Memoria.")
    layers = tuple(layer for layer in _active_mods(game) if layer.name != module_name)
    return (compile_battle_names(package, game, module_name, glin_art_source, glin_shape_source),
            _write_ship_stock(package), *_write_ship_text(package, layers))
