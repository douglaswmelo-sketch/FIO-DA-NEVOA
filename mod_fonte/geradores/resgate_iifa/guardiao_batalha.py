"""Configura o Guardião de Iifa e ajusta a luta da Caverna de Gelo."""

from pathlib import Path


GUARDIAO_BATTLE = 116
GUARDIAO_FIELD = 1652
SC_IIFA = 12070
CAVERNA_BATTLE = 21
CAVERNA_FIELD = 308
SC_CAVERNA = 12005


def write_guardian_battle(package: Path) -> Path:
    """Escreve os dois ajustes de combate do complemento."""
    patch = f"""\
// Guardião de Iifa. Arena usada nas batalhas nativas do campo 1652.
== Condition: ScenarioCounter >= {SC_IIFA} and FieldId = {GUARDIAO_FIELD} ==
== Battle: {GUARDIAO_BATTLE} ==
BattleBackground: BBG_B077
Runaway: False
NoGameOver: False
NoExp: False
AfterEvent: False
SpecialStart: True
BackAttack: False
Preemptive: False
WinPose: True
= Pattern: 0 =
AP: 5
= Enemy: 0 =
Level: 17
MaxHP: 1550
MaxMP: 24
Speed: 16
Strength: 14
Magic: 13
PhysicalDefence: 8
MagicalDefence: 8
MaxDamageLimit: 95
Category: 0
ResistStatus: Death,Petrify,GradualPetrify
GuardElement: 0
AbsorbElement: 0
HalfElement: 0
WeakElement: 0
WinExp: 1050
WinGil: 500
WinItems: 238 255 255 255
StealItems: 236 255 255 255
WinCardRate: 0
BlueMagic: 0
= Attack: 0 =
Power: 14
= Attack: 1 =
// Mustard Bomb mantém a animação e causa dano sem aplicar Heat.
ScriptId: 9
Power: 12
Elements: 0
AddStatusNo: 0
= Attack: 2 =
Power: 12
= Attack: 3 =
// Converte o efeito coletivo de LV5 Death em dano baixo sem condição de nível.
ScriptId: 9
Power: 8
Elements: 0
AddStatusNo: 0
= Attack: 4 =
Power: 14
= Attack: 5 =
Power: 15
= Attack: 6 =
Power: 12
== Condition: None ==

// A versão autoral do encontro de gelo usa as duas criaturas e fases originais.
== Condition: ScenarioCounter = {SC_CAVERNA} and FieldId = {CAVERNA_FIELD} ==
== Battle: {CAVERNA_BATTLE} ==
= EnemyByName: Black Waltz 1 =
Level: 15
MaxHP: 1300
Speed: 16
Strength: 14
Magic: 14
Spirit: 14
MaxDamageLimit: 100
WinExp: 550
WinGil: 420
= EnemyByName: Sealion =
Level: 14
MaxHP: 800
Speed: 16
Strength: 14
Magic: 13
MaxDamageLimit: 90
WinExp: 430
WinGil: 260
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
