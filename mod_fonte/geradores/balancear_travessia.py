"""Gera os ajustes de balanceamento da Travessia para importar no Hades Workshop."""

import argparse
from pathlib import Path

from travessia import pack, read_sections
from travessia_encontros import patch_world
from travessia_itens import apply_items_balance


FIELDS = (70, 1455, 2458)
CLIPPER = (185, 0)
LIZARD_MAN = (201, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scripts", type=Path, required=True, help="pacote de scripts do Ato 1")
    parser.add_argument("--mundo", type=Path, required=True, help="mapas-múndi do mod")
    parser.add_argument("--saida", type=Path, required=True, help="nova pasta de trabalho")
    args = parser.parse_args()

    try:
        scripts = read_sections(args.scripts, "FIELDSCRIPT")
        fields = {field_id: scripts[field_id] for field_id in FIELDS}
        apply_items_balance(fields)
        world = read_sections(args.mundo, "WORLDSCRIPT")
        revised_world = {9000: patch_world(world[9000], CLIPPER, LIZARD_MAN)}
        args.saida.mkdir(parents=True, exist_ok=False)
        (args.saida / "balanceamento_campos.txt").write_text(pack(fields, "FIELDSCRIPT"), encoding="utf-8", newline="\n")
        (args.saida / "balanceamento_mundo.txt").write_text(pack(revised_world, "WORLDSCRIPT"), encoding="utf-8", newline="\n")
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f"Balanceamento da Travessia: {error}\n")
    print(f"Balanceamento gerado em {args.saida}: mapas 70, 1455, 2458 e mapa-múndi 9000")


if __name__ == "__main__":
    main()
