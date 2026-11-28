"""Define a escavadeira de Burmecia como um encontro Memoria isolado."""

from pathlib import Path


ESCAVADOR_BATTLE = 26


def write_excavator_battle(package: Path) -> Path:
    """Traz Armstrong para a escavação e ajusta o combate para o início do Ato 2."""
    patch = f"""\
// Escavador da escavação de Burmecia. Fundo de batalha da residência.
== Condition: ScenarioCounter = 12070 and FieldId = 754 ==
== Battle: {ESCAVADOR_BATTLE} ==
BattleBackground: BBG_B038
Runaway: False
NoGameOver: False
AfterEvent: False
SpecialStart: False
BackAttack: False
Preemptive: False
WinPose: True
= Pattern: 0 =
AP: 4
= Enemy: 0 =
Level: 15
MaxHP: 1400
MaxMP: 28
Speed: 16
Strength: 14
Magic: 14
PhysicalDefence: 10
MagicalDefence: 7
MaxDamageLimit: 120
WinExp: 840
WinGil: 390
WinItems: 237 255 255 255
StealItems: 236 255 255 255
WinCardRate: 0
BlueMagic: 0
= Attack: 0 =
Power: 18
= Attack: 1 =
Power: 17
= Attack: 2 =
// Descarga coletiva moderada. A animação original serve para a descarga.
ScriptId: 9
Power: 10
Elements: 4
AddStatusNo: 0
= Attack: 3 =
// Disparo pontual. O efeito original levaria o alvo a 1 HP.
ScriptId: 9
Power: 14
Elements: 4
AddStatusNo: 0
== Condition: None ==
"""
    dest = package / "BattlePatch.txt"
    package.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        existing = dest.read_text(encoding="utf-8-sig")
        if existing != patch:
            raise ValueError(f"Já há um BattlePatch diferente em {package}")
    else:
        dest.write_text(patch, encoding="utf-8")
    return dest
