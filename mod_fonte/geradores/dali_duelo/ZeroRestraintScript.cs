using System;
using Memoria;

namespace FioDaNevoa.Dali
{
    [BattleScript(Id)]
    public sealed class ZeroRestraintScript : IBattleScript
    {
        public const int Id = 1602;

        private readonly BattleCalculator _battle;

        public ZeroRestraintScript(BattleCalculator battle)
        {
            _battle = battle;
        }

        public void Perform()
        {
            if (_battle.Caster.IsPlayer || !_battle.Target.IsPlayer)
                return;

            uint hp = _battle.Target.Data.cur.hp;
            if (hp <= 1)
                return;

            uint remainingBeforeKnockout = hp - 1;
            uint attackPower = (uint)Math.Max(_battle.Command.Power, 0);
            _battle.Target.Flags |= CalcFlag.HpAlteration;
            _battle.Target.HpDamage = (int)Math.Min(remainingBeforeKnockout, attackPower);
        }
    }
}
