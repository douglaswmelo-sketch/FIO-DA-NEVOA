using System;
using Memoria;
using Memoria.Assets;
using UnityEngine;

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
            bool portugues = Localization.CurrentDisplaySymbol == "US";
            int fase = FF9StateSystem.EventState.ScenarioCounter;
            if (mapa.fldMapNo == 308 && mapa.btlMapNo == 21 && fase == 12005)
            {
                var inimigos = FF9StateSystem.Battle.FF9Battle.enemy_type;
                // A formação 21 guarda a fera antes do cavaleiro.
                inimigos[0].name = portugues ? "Sentinela de Gelo" : "Ice Sentinel";
                inimigos[1].name = portugues ? "Cavaleiro Sem Rosto" : "Faceless Knight";
                return;
            }
            if (mapa.fldMapNo == 400 && mapa.btlMapNo == 922)
            {
                ApresentarUnidadeZero();
                return;
            }

            string nome = NomeDoChefe(mapa.fldMapNo, mapa.btlMapNo,
                fase, portugues);
            if (nome == null)
                return;

            foreach (BattleUnit unidade in BattleState.EnumerateUnits())
            {
                if (!unidade.IsPlayer)
                {
                    unidade.EnemyType.name = nome;
                    if (mapa.fldMapNo == 401 && mapa.btlMapNo == 312 && unidade.Data.gameObject != null)
                    {
                        var encaixes = unidade.Data.gameObject.GetComponent<EncaixesVarmont>();
                        if (encaixes == null)
                            encaixes = unidade.Data.gameObject.AddComponent<EncaixesVarmont>();
                        encaixes.Iniciar(unidade, portugues);
                    }
                }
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

    public sealed class EncaixesVarmont : MonoBehaviour
    {
        private static readonly int[] Limites = { 75, 50, 25 };
        private static readonly string[] FalasPt =
        {
            "O primeiro encaixe afrouxou.",
            "O segundo encaixe perdeu a luz.",
            "O terceiro encaixe cedeu. Falta um."
        };
        private static readonly string[] FalasEn =
        {
            "The first fitting has loosened.",
            "The second fitting went dark.",
            "The third fitting gave way. One left."
        };

        private BattleUnit _varmont;
        private bool _portugues;
        private int _etapa;
        private float _proximaFala;

        public void Iniciar(BattleUnit unidade, bool portugues)
        {
            if (_varmont != null)
                return;
            _varmont = unidade;
            _portugues = portugues;
        }

        private void Update()
        {
            if (_varmont == null || _etapa == Limites.Length || Time.unscaledTime < _proximaFala ||
                _varmont.CurrentHp == 0 || !_varmont.IsTargetable)
                return;
            if (_varmont.CurrentHp * 100u > _varmont.MaximumHp * (uint)Limites[_etapa])
                return;
            var painel = UIManager.Battle;
            if (painel == null || !painel.isActiveAndEnabled)
                return;

            painel.SetBattleMessage((_portugues ? FalasPt : FalasEn)[_etapa], 4);
            _etapa++;
            _proximaFala = Time.unscaledTime + 2f;
        }
    }
}
