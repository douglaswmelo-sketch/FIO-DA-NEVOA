"""Configura o duelo de Cleyra na formação solo de Iron Man."""

from pathlib import Path


CAVALEIRO_BATTLE = 922
CAVALEIRO_FIELD = 1107
SC_CLEYRA = 12070


def write_knight_battle(package: Path) -> Path:
    """Escreve o patch de batalha do posto de observação."""
    patch = f"""\
// Duelo do Cavaleiro Sem Rosto no posto de observação de Cleyra.
== Condition: ScenarioCounter >= {SC_CLEYRA} and FieldId = {CAVALEIRO_FIELD} ==
== Battle: {CAVALEIRO_BATTLE} ==
BattleBackground: BBG_B057
Runaway: False
NoGameOver: False
AfterEvent: False
SpecialStart: False
BackAttack: False
Preemptive: False
WinPose: True
= Pattern: 0 =
AP: 5
= Enemy: 0 =
Level: 17
MaxHP: 1900
MaxMP: 16
Speed: 18
Strength: 16
Magic: 15
PhysicalDefence: 14
MagicalDefence: 8
MaxDamageLimit: 150
WinExp: 960
WinGil: 450
WinItems: 237 255 255 255
StealItems: 236 255 255 255
WinCardRate: 0
BlueMagic: 0
= Attack: 0 =
Power: 25
= Attack: 2 =
// Helm Divide causa dano moderado em vez de deixar o alvo com 1 HP.
ScriptId: 9
Power: 16
AddStatusNo: 0
= Attack: 3 =
Power: 19
= Attack: 5 =
// Na última ação da armadura, o efeito é Protect em vez de Vanish.
AddStatusNo: 7
== Condition: None ==
"""
    dest = package / "BattlePatch.txt"
    package.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        if dest.read_text(encoding="utf-8-sig") != patch:
            raise ValueError(f"Já há um BattlePatch diferente em {package}")
    else:
        dest.write_text(patch, encoding="utf-8")
    return dest
