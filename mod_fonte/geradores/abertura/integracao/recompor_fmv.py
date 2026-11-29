"""Recompõe e verifica o FMV distribuído em partes no GitHub."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile


def recompose(parts: Path, output: Path) -> None:
    manifest = json.loads((parts / 'manifesto.json').read_text(encoding='utf-8'))
    records = manifest['partes']
    if not records:
        raise ValueError('Manifesto sem partes.')
    output.parent.mkdir(parents=True, exist_ok=True)
    sha = hashlib.sha256()
    total = 0
    with tempfile.NamedTemporaryFile(dir=output.parent, suffix='.parcial', delete=False) as handle:
        temporary = Path(handle.name)
        try:
            for index, part in enumerate(records, 1):
                name = f'{index:03}.bin'
                if part['arquivo'] != name:
                    raise ValueError(f'Parte fora de ordem: {name}')
                data = (parts / name).read_bytes()
                if len(data) != part['bytes'] or hashlib.sha256(data).hexdigest() != part['sha256']:
                    raise ValueError(f'Parte corrompida: {name}')
                handle.write(data)
                sha.update(data)
                total += len(data)
            if total != manifest['bytes'] or sha.hexdigest() != manifest['sha256']:
                raise ValueError('O vídeo recomposto diverge do manifesto.')
            handle.close()
            os.replace(temporary, output)
        finally:
            handle.close()
            temporary.unlink(missing_ok=True)
    print(f'{output} conferido por SHA-256 ({total} bytes).')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('partes', type=Path)
    cli.add_argument('saida', type=Path)
    args = cli.parse_args()
    recompose(args.partes, args.saida)
