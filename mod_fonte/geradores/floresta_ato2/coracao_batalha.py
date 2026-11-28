"""Configura o Coração de Pedra no ninho da Floresta Petrificada."""

from pathlib import Path


CORACAO_BATTLE = 119
CORACAO_FIELD = 257
SC_FLORESTA = 12070


def write_stone_heart_battle(package: Path) -> Path:
    """Escreve o ajuste da formação solo no fundo de batalha do ninho."""
    patch = f"""\
// Coração de Pedra. A formação solo de Stroper preserva a composição do grupo.
== Condition: ScenarioCounter >= {SC_FLORESTA} and FieldId = {CORACAO_FIELD} ==
== Battle: {CORACAO_BATTLE} ==
BattleBackground: BBG_B015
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
Level: 18
MaxHP: 2200
MaxMP: 0
Speed: 18
Strength: 15
Magic: 15
PhysicalDefence: 14
MagicalDefence: 8
MaxDamageLimit: 140
Category: 0
ResistStatus: Death,Petrify,GradualPetrify
GuardElement: 0
AbsorbElement: 0
HalfElement: 0
WeakElement: 1
WinExp: 1050
WinGil: 480
WinItems: 237 255 255 255
StealItems: 236 255 255 255
WinCardRate: 0
BlueMagic: 0
= Attack: 0 =
Power: 22
= Attack: 2 =
// As raízes revidam com dano. A petrificação pertence à cena de campo.
ScriptId: 9
Power: 15
AddStatusNo: 0
= Attack: 3 =
Power: 18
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
