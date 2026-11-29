"""Compila o gatilho de Novo Jogo e empacota a abertura para o Memoria Steam."""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess


MOD = "OFioDaNevoaAbertura"
MOVIE = "FMVFioAbertura"
LANGUAGES = {"us", "uk", "jp", "gr", "fr", "it", "es"}
EVENT_SCRIPT = "evt_alex1_ts_opening.eb.bytes"
EVENT_FOLDER = Path("StreamingAssets/assets/resources/commonasset/eventengine/eventbinary/field")
MOVIE_DIR = Path("StreamingAssets/ma")
AUDIO_DIR = Path("StreamingAssets/Assets/Resources/Sounds/Sounds02/Movie_")
COMPILER_REFERENCES = (
    "mscorlib.dll", "System.dll", "System.Core.dll", "Assembly-CSharp.dll", "UnityEngine.dll", "Memoria.Prime.dll",
)
MOD_DESCRIPTION = f"""<Mod>
    <Name>O Fio da Névoa - Abertura</Name>
    <InstallationPath>{MOD}</InstallationPath>
    <Description>A Vila ao Amanhecer, filme original no início de Novo Jogo.</Description>
</Mod>
"""


HANDSHAKE = """\
    if ( ( General_FieldEntrance == 0 ) && ( General_ScenarioCounter < 12000 ) ) {
        DisableMove(  )
        DisableMenu(  )
        set VAR_GenUInt8_247 = 0
        set VAR_GenUInt8_246 = 1
        while ( ( VAR_GenUInt8_246 == 1 ) && ( VAR_GenUInt8_247 < 18 ) ) {
            Wait( 5 )
            set VAR_GenUInt8_247 = VAR_GenUInt8_247 + 1
        }
        set VAR_GenUInt8_247 = 0
        while ( ( VAR_GenUInt8_246 == 2 ) && ( VAR_GenUInt8_247 < 160 ) ) {
            Wait( 15 )
            set VAR_GenUInt8_247 = VAR_GenUInt8_247 + 1
        }
        set VAR_GenUInt8_246 = 0
        set VAR_GenUInt8_247 = 0
    }
"""


def campo_abertura(path: Path) -> str:
    roteiro = path.read_text(encoding="utf-8-sig")
    campo = re.search(r"(?ms)^#HW fileid 70\b.*?(?=^#HW fileid |\Z)", roteiro)
    if not campo:
        raise ValueError("A fonte não contém o campo 70")
    return "#HW filetype FIELDSCRIPT\n\n" + campo[0].rstrip() + "\n"


def inserir_filme(roteiro: str) -> str:
    for marca in ("SetCharacterLevel( 1, 12 )", "SetHP( 1, 9999 )", "SetMP( 1, 999 )", "Field( 1462 )"):
        if roteiro.count(marca) != 1:
            raise ValueError(f"O campo 70 não corresponde ao Ato 1 balanceado: {marca}")
    if "VAR_GenUInt8_246" in roteiro or "VAR_GenUInt8_247" in roteiro:
        raise ValueError("Os bytes de preparação já são usados no campo 70")

    musica = "    RunSoundCode( 0, 136 )"
    if roteiro.count(musica) != 1:
        raise ValueError("Não foi possível fixar a abertura antes da música de campo")
    return roteiro.replace(musica, HANDSHAKE + musica, 1)


def compilar_campo(base: Path, destino: Path, jogo: Path, hades: Path) -> None:
    shutil.copyfile(hades.with_name("ScriptAPI.txt"), destino / "ScriptAPI.txt")
    roteiro = destino / "campo70.txt"
    roteiro.write_text(inserir_filme(campo_abertura(base)), encoding="utf-8", newline="\n")
    conferido = destino / "campo70_reexportado.txt"
    pacote = destino / "steam"
    comandos = destino / "comandos_hades.txt"
    comandos.write_text(
        "config exit_on_stop true\nconfig error_stop true\nconfig warning_stop false\n"
        "config steam_language_save 127\n"
        f'open "{(jogo / "FF9_Launcher.exe").as_posix()}"\nload field\n'
        f'import script "{roteiro.as_posix()}"\n'
        f'export script field "{conferido.as_posix()}" 70\n'
        f'save steam "{pacote.as_posix()}" asset field\nexit\n',
        encoding="utf-8",
    )
    subprocess.run([str(hades), "-i", str(comandos), "-o", str(destino / "hades.log")], cwd=destino, check=True)
    campo = campo_abertura(conferido)
    for trecho in ("set VAR_GenUInt8_246 = 1", "VAR_GenUInt8_246 == 2", "Field( 1462 )"):
        if campo.count(trecho) != 1:
            raise RuntimeError(f"Hades não conferiu o campo 70 compilado: {trecho}")
    trechos = list((pacote / EVENT_FOLDER).rglob(EVENT_SCRIPT))
    if {path.parent.name for path in trechos} != LANGUAGES:
        raise RuntimeError("Hades não produziu os sete scripts de abertura")


def compilar_extensao(destino: Path, jogo: Path) -> None:
    compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    managed = jogo / "x64/FF9_Data/Managed"
    dll = destino / f"steam/StreamingAssets/Scripts/Memoria.Scripts.{MOD}.dll"
    dll.parent.mkdir(parents=True, exist_ok=True)
    fonte = Path(__file__).with_name("AberturaVila.cs").resolve()
    subprocess.run([
        str(compiler), "/nologo", "/noconfig", "/nostdlib", "/target:library", "/optimize+",
        "/out:" + str(dll), *["/reference:" + str(managed / lib) for lib in COMPILER_REFERENCES], str(fonte),
    ], check=True)


def pacote_video(mp4: Path, audio: Path, destino: Path, ffmpeg: Path) -> None:
    pacote = destino / "steam"
    filme = pacote / MOVIE_DIR / f"{MOVIE}.bytes"
    som = pacote / AUDIO_DIR / f"{MOVIE}.akb.bytes"
    if not audio.is_file():
        raise FileNotFoundError(audio)
    filme.parent.mkdir(parents=True, exist_ok=True)
    som.parent.mkdir(parents=True, exist_ok=True)
    # The native player advances at 15/sourceFPS. A 15 FPS stream tracks the FMV audio clock.
    subprocess.run([
        str(ffmpeg), "-hide_banner", "-v", "error", "-nostdin", "-n", "-i", str(mp4),
        "-map", "0:v:0", "-vf", "fps=15,scale=1280:720:flags=lanczos,setsar=1", "-an",
        "-c:v", "libtheora", "-q:v", "9", "-pix_fmt", "yuv420p", "-f", "ogg", str(filme),
    ], check=True)
    shutil.copyfile(audio, som)
    (pacote / "ModDescription.xml").write_text(MOD_DESCRIPTION, encoding="utf-8")


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    for nome in ("base", "saida", "jogo", "hades", "master", "audio", "ffmpeg"):
        cli.add_argument(f"--{nome}", required=True, type=Path)
    args = cli.parse_args()
    jogo = args.jogo.resolve(strict=True)
    saida = args.saida.resolve()
    if saida == jogo or jogo in saida.parents:
        cli.error("Gere o pacote fora da pasta do jogo")
    saida.mkdir(parents=True, exist_ok=False)
    compilar_campo(args.base.resolve(strict=True), saida, jogo, args.hades.resolve(strict=True))
    compilar_extensao(saida, jogo)
    pacote_video(args.master.resolve(strict=True), args.audio.resolve(strict=True), saida, args.ffmpeg.resolve(strict=True))
    print(f"Pacote Steam compilado em {saida / 'steam'}")


if __name__ == "__main__":
    main()
