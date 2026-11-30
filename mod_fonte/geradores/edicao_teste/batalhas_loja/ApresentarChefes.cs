using System;
using Memoria;
using Memoria.Assets;

namespace FioDaNevoa.Batalhas
{
    public sealed class ApresentarChefes : IOverloadOnBattleInitScript
    {
        private const string AssemblyDoDuelo = "Memoria.Scripts.OFioDaNevoaDueloDali";
        private const string ApresentacaoDoDuelo = "FioDaNevoa.Dali.ApresentarUnidadeZero";

        public void OnBattleInit()
        {
#if ARTE_BATALHA_GLIN
            ArteBatalhaGlin.Aplicar();
#endif
            var mapa = FF9StateSystem.Common.FF9;
            if (mapa.fldMapNo == 400 && mapa.btlMapNo == 922)
            {
                ApresentarUnidadeZero();
                return;
            }

            string nome = NomeDoChefe(mapa.fldMapNo, mapa.btlMapNo,
                FF9StateSystem.EventState.ScenarioCounter, Localization.CurrentDisplaySymbol == "US");
            if (nome == null)
                return;

            foreach (BattleUnit unidade in BattleState.EnumerateUnits())
            {
                if (!unidade.IsPlayer)
                    unidade.EnemyType.name = nome;
            }
        }

        private static string NomeDoChefe(int campo, int formacao, int fase, bool portugues)
        {
            if (fase < 12070)
                return null;
            switch (campo)
            {
                case 754:
                    if (formacao == 26 && fase == 12070)
                        return portugues ? "Escavador Corrompido" : "Corrupted Excavator";
                    break;
                case 1107:
                    if (formacao == 922)
                        return portugues ? "Cavaleiro Sem Rosto" : "Faceless Knight";
                    break;
                case 257:
                    if (formacao == 119)
                        return portugues ? "Coração de Pedra" : "Stone Heart";
                    break;
                case 1652:
                    if (formacao == 116)
                        return portugues ? "Guardião de Iifa" : "Guardian of Iifa";
                    break;
                case 401:
                    if (formacao == 312)
                        return "Varmont";
                    break;
            }
            return null;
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
