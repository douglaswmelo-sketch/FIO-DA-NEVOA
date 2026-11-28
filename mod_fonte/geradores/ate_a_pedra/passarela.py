"""Acrescenta a arte da passarela à margem original sem substituir seu atlas."""

import argparse
import struct
from pathlib import Path


FIELD_NAME = "FBG_N04_EVFT_MAP075_EF_NRV_0"
# O BGS da Steam e o BGS do Moguri têm 27 camadas nativas, de 0 a 26.
OVERLAY_ID = 27
IMAGE_NAME = "passarela.png"
TEXTURE_SIZE = (400, 128)
OVERLAY = """\
USE_BASE_SCENE

OVERLAY
CameraId: 0
ViewportId: 0
Position: 102, 176, 2218
Size: 100, 32
Image: passarela.png
Shader: PSX/FieldMap_Abr_None
"""


def write_bridge(mod_root: Path, source: Path) -> list[Path]:
    png = source.read_bytes()
    if (len(png) < 33 or png[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR"
            or struct.unpack_from(">II", png, 16) != TEXTURE_SIZE):
        raise ValueError(f"{source}: esperado PNG de 400 × 128 px")

    field = mod_root / "StreamingAssets" / "assets" / "resources" / "FieldMaps" / FIELD_NAME
    payload = {field / IMAGE_NAME: png, field / f"{FIELD_NAME}.bgx": OVERLAY.encode("utf-8")}
    for path, content in payload.items():
        if path.exists() and path.read_bytes() != content:
            raise ValueError(f"Arquivo conflitante no pacote: {path}")
    field.mkdir(parents=True, exist_ok=True)
    for path, content in payload.items():
        path.write_bytes(content)
    return list(payload)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mod", type=Path, help="Pasta do mod Steam da missão")
    parser.add_argument(
        "--png",
        type=Path,
        default=Path(__file__).resolve().parents[3] / "artes" / "ate_a_pedra" / IMAGE_NAME,
    )
    args = parser.parse_args()
    for path in write_bridge(args.mod, args.png):
        print(path)


if __name__ == "__main__":
    main()
