"""Ajusta a formação da Unidade Zero somente para o núcleo de Dali."""

from pathlib import Path


DUEL_BATTLE = 922
DUEL_FIELD = 400
DUEL_SCENARIO = 12070
RESTRAINT_SCRIPT = 1602


def write_duel_battle(package: Path) -> Path:
    """Grava a formação solo, sem recompensas e com golpes contidos."""
    patch = f"""\
// Unidade Zero. BBG_B046 é a arena usada na própria fábrica.
== Condition: ScenarioCounter >= {DUEL_SCENARIO} and FieldId = {DUEL_FIELD} ==
== Battle: {DUEL_BATTLE} ==
BattleBackground: BBG_B046
Runaway: True
NoGameOver: True
NoExp: True
AfterEvent: False
SpecialStart: False
BackAttack: False
Preemptive: False
WinPose: False
= Pattern: 0 =
AP: 0
= Enemy: 0 =
Level: 17
MaxHP: 65000
MaxMP: 24
Speed: 14
Strength: 10
Magic: 10
PhysicalDefence: 16
MagicalDefence: 12
MaxDamageLimit: 24
Category: 0
ResistStatus: Death,Petrify,GradualPetrify,Stop,Freeze,Heat,Venom,Sleep,Confuse,Berserk,Poison,EasyKill,Doom
WinExp: 0
WinGil: 0
WinItems: 255 255 255 255
StealItems: 255 255 255 255
WinCardRate: 0
BlueMagic: 0
= Attack: 0 =
ScriptId: {RESTRAINT_SCRIPT}
Power: 18
AddStatusNo: 0
= Attack: 2 =
// Helm Divide usa a animação original com dano leve sem reduzir Vivi a 1 PV.
ScriptId: {RESTRAINT_SCRIPT}
Power: 20
AddStatusNo: 0
= Attack: 3 =
ScriptId: {RESTRAINT_SCRIPT}
Power: 24
AddStatusNo: 0
= Attack: 5 =
// Protect substitui Vanish para manter a Unidade Zero selecionável.
AddStatusNo: 7
== Condition: None ==
"""
    dest = package / "BattlePatch.txt"
    package.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.read_text(encoding="utf-8-sig") != patch:
        raise ValueError(f"Já há um BattlePatch diferente em {package}")
    dest.write_text(patch, encoding="utf-8")
    return dest
