"""Configura Varmont e compila o nome contextual para a formação de Dali."""

import os
import subprocess
from pathlib import Path


BATTLE, FIELD = 312, 401
ASSEMBLY = "Memoria.Scripts.OFioDaNevoaCoracaoAncora.dll"


def write_varmont_battle(package: Path) -> Path:
    patch = f"""\
// Armadura de Varmont. A formação de Alexandria recua ao perder os últimos encaixes.
== Condition: ScenarioCounter >= 12070 and FieldId = {FIELD} ==
== Battle: {BATTLE} ==
BattleBackground: BBG_B046
Runaway: True
NoGameOver: True
NoExp: False
AfterEvent: False
SpecialStart: True
BackAttack: False
Preemptive: False
WinPose: False
= Pattern: 0 =
AP: 6
= Enemy: 0 =
Level: 20
MaxHP: 3650
MaxMP: 150
Speed: 17
Strength: 16
Magic: 16
PhysicalDefence: 10
MagicalDefence: 11
MaxDamageLimit: 145
ResistStatus: Death,Petrify,GradualPetrify,Stop,Freeze,Heat,Sleep,EasyKill,Doom
WinExp: 1440
WinGil: 760
WinItems: 238 255 255 255
WinCardRate: 0
StealItems: 255 255 255 255
= Attack: 0 =
Power: 27
AddStatusNo: 0
= Attack: 1 =
Power: 23
AddStatusNo: 0
== Condition: None ==
"""
    target = package / "BattlePatch.txt"
    package.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.read_text(encoding="utf-8-sig") != patch:
        raise ValueError("O pacote contém outro BattlePatch")
    target.write_text(patch, encoding="utf-8")
    return target


def compile_varmont(package: Path, game: Path) -> Path:
    managed = game.resolve() / "x64/FF9_Data/Managed"
    compiler = (Path(os.environ.get("WINDIR", r"C:\Windows")) / "Microsoft.NET" /
                "Framework64/v4.0.30319/csc.exe")
    target = package.resolve() / "StreamingAssets/Scripts" / ASSEMBLY
    if target.is_relative_to(game.resolve()):
        raise ValueError("Compile a DLL fora da instalação")
    target.parent.mkdir(parents=True, exist_ok=True)
    refs = ("mscorlib.dll", "System.dll", "System.Core.dll", "Assembly-CSharp.dll", "UnityEngine.dll")
    subprocess.run([
        str(compiler), "/nologo", "/noconfig", "/nostdlib", "/target:library", "/optimize+",
        "/out:" + str(target), *("/reference:" + str(managed / filename) for filename in refs),
        str(Path(__file__).with_name("ApresentarVarmont.cs").resolve()),
    ], check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return target
