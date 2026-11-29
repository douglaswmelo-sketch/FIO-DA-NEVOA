using System;
using Memoria;

namespace FioDaNevoa.Dali
{
    public sealed class ApresentarVarmont : IOverloadOnBattleInitScript
    {
        private const string AssemblyDoDuelo = "Memoria.Scripts.OFioDaNevoaDueloDali";
        private const string ApresentacaoDoDuelo = "FioDaNevoa.Dali.ApresentarUnidadeZero";

        public void OnBattleInit()
        {
            var campo = FF9StateSystem.Common.FF9;
            if (campo.fldMapNo == 400 && campo.btlMapNo == 922)
            {
                ApresentarUnidadeZero();
                return;
            }
            if (campo.fldMapNo != 401 || campo.btlMapNo != 312 || FF9StateSystem.EventState.ScenarioCounter < 12070)
                return;

            foreach (BattleUnit unidade in BattleState.EnumerateUnits())
            {
                if (!unidade.IsPlayer)
                    unidade.EnemyType.name = "Varmont";
            }
        }

        private static void ApresentarUnidadeZero()
        {
            foreach (var modulo in AppDomain.CurrentDomain.GetAssemblies())
            {
                if (modulo.GetName().Name != AssemblyDoDuelo)
                    continue;

                Type tipo = modulo.GetType(ApresentacaoDoDuelo);
                if (tipo != null)
                    ((IOverloadOnBattleInitScript)Activator.CreateInstance(tipo)).OnBattleInit();
                return;
            }
        }
    }
}
