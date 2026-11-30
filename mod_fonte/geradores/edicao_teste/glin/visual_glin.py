"""Gera os parâmetros visuais de Glin sobre o rig de batalha do Vivi da instalação local."""

from pathlib import Path


BATTLE_PARAMETERS = Path("StreamingAssets/Data/Characters/BattleParameters.csv")


def escrever_visual_glin(game: Path, pacote: Path) -> Path:
    """Emite somente a linha de Glin. A DLL aplica a paleta aos atlas da própria instalação."""
    arquivo_nativo = game / BATTLE_PARAMETERS
    linhas = arquivo_nativo.read_text(encoding="utf-8-sig").splitlines()
    vivis = [linha.partition(";#")[0].split(";") for linha in linhas if linha.startswith("2;")]
    if len(vivis) != 1 or not any(linha.strip() == "#! IncludeWeaponSound" for linha in linhas):
        raise ValueError(f"Parâmetros de batalha incompatíveis em {arquivo_nativo}.")

    linha = vivis[0]
    if (
        len(linha) != 46
        or linha[2:4] != ["GEO_MAIN_B0_006", "GEO_MAIN_B0_028"]
        or not all(animacao.startswith("ANH_MAIN_B0_006_") for animacao in linha[5:39])
    ):
        raise ValueError(f"Rig ou animações de Vivi incompatíveis em {arquivo_nativo}.")

    # Glin mantém o chapéu no Transe. As duas formas usam o mesmo rig, animações e pontos de fixação.
    linha[0:5] = ["119", "face_glin", linha[2], linha[2], "255, 160, 128"]
    destino = pacote / BATTLE_PARAMETERS
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("#! IncludeWeaponSound\n" + ";".join(linha) + ";# Glin\n", encoding="utf-8")
    return destino
