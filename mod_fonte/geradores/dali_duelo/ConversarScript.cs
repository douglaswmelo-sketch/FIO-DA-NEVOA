using System;
using System.Collections;
using Memoria;
using Memoria.Assets;
using Memoria.Data;
using UnityEngine;

namespace FioDaNevoa.Dali
{
    internal static class DialogoUnidadeZero
    {
        internal const int Rendicao = 13071;
        internal const int PrimeiroAssunto = 13072;
        internal const int SegundoAssunto = 13073;
        internal static bool EmConversa;

        internal static bool EmDali
        {
            get
            {
                var mapa = FF9StateSystem.Common.FF9;
                return mapa.fldMapNo == 400 && mapa.btlMapNo == 922
                    && FF9StateSystem.EventState.ScenarioCounter >= 12070
                    && Flag(13068) && !Flag(13069);
            }
        }

        internal static bool Portugues
        {
            get { return Localization.CurrentDisplaySymbol == "US"; }
        }

        internal static bool Flag(int indice)
        {
            return (FF9StateSystem.EventState.gEventGlobal[indice >> 3] & (1 << (indice & 7))) != 0;
        }

        internal static void Marcar(int indice)
        {
            FF9StateSystem.EventState.gEventGlobal[indice >> 3] |= (byte)(1 << (indice & 7));
        }
    }

    public sealed class ApresentarUnidadeZero : IOverloadOnBattleInitScript
    {
        public void OnBattleInit()
        {
            if (!DialogoUnidadeZero.EmDali)
                return;

            DialogoUnidadeZero.EmConversa = false;
            foreach (BattleUnit unit in BattleState.EnumerateUnits())
            {
                if (!unit.IsPlayer)
                    unit.EnemyType.name = DialogoUnidadeZero.Portugues ? "Unidade Zero" : "Unit Zero";
            }
        }
    }

    [BattleScript(Id)]
    public sealed class ConversarScript : IBattleScript
    {
        public const int Id = 180;
        private const byte PrioridadeFala = 7;
        private readonly BattleCalculator _turno;

        private static readonly string[][] Portugues =
        {
            new[] { "Vivi: Os pequenos contam estrelas\nquando escurece na vila.",
                    "Unidade Zero: Informação irrelevante." },
            new[] { "Vivi: A sopa da Quina sempre tem\ngosto de sapo. Eu como assim mesmo.",
                    "Unidade Zero: Por que você come?" },
            new[] { "Vivi: Porque ela fez pra mim.\nÉ o jeito dela de cuidar.",
                    "Unidade Zero: A ordem continua aqui.\nMas eu posso baixar a mão." }
        };

        private static readonly string[][] Ingles =
        {
            new[] { "Vivi: The little ones count stars\nwhen it gets dark in the village.",
                    "Unit Zero: Irrelevant information." },
            new[] { "Vivi: Quina's soup always tastes\nlike frogs. I eat it anyway.",
                    "Unit Zero: Why do you eat it?" },
            new[] { "Vivi: Because Quina made it for me.\nThat's how Quina shows she cares.",
                    "Unit Zero: The order is still here.\nBut I can put my hand down." }
        };

        public ConversarScript(BattleCalculator turno)
        {
            _turno = turno;
        }

        public void Perform()
        {
            var combate = FF9StateSystem.Battle.FF9Battle;
            if (!PodeFalar(combate) || DialogoUnidadeZero.EmConversa
                || _turno.Caster.PlayerIndex != CharacterId.Vivi || _turno.Target.IsPlayer)
                return;

            int assunto;
            if (!DialogoUnidadeZero.Flag(DialogoUnidadeZero.PrimeiroAssunto))
            {
                assunto = 0;
                DialogoUnidadeZero.Marcar(DialogoUnidadeZero.PrimeiroAssunto);
            }
            else if (!DialogoUnidadeZero.Flag(DialogoUnidadeZero.SegundoAssunto))
            {
                assunto = 1;
                DialogoUnidadeZero.Marcar(DialogoUnidadeZero.SegundoAssunto);
            }
            else
            {
                assunto = 2;
            }

            DialogoUnidadeZero.EmConversa = true;
            var hud = UIManager.Battle;
            string[] falas = (DialogoUnidadeZero.Portugues ? Portugues : Ingles)[assunto];
            hud.StartCoroutine(TrocarFalas(hud, combate, falas, assunto == 2));
        }

        private static bool PodeFalar(FF9StateBattleSystem combate)
        {
            return DialogoUnidadeZero.EmDali
                && combate.btl_phase == FF9StateBattleSystem.PHASE_NORMAL
                && !DialogoUnidadeZero.Flag(DialogoUnidadeZero.Rendicao);
        }

        private IEnumerator TrocarFalas(BattleHUD hud, FF9StateBattleSystem combate, string[] falas, bool ultima)
        {
            BTL_DATA vivi = _turno.Caster.Data;
            BTL_DATA unidade = _turno.Target.Data;
            byte atbVivi = vivi.bi.atb;
            byte atbUnidade = unidade.bi.atb;
            vivi.bi.atb = 0;
            unidade.bi.atb = 0;
            btl_cmd.KillAllCommands(unidade);

            try
            {
                foreach (string fala in falas)
                {
                    hud.SetBattleMessage(fala, PrioridadeFala);
                    float inicio = Time.realtimeSinceStartup;
                    while (PodeFalar(combate) && Time.realtimeSinceStartup - inicio < 8f)
                    {
                        if (!hud.IsMessageQueued(fala))
                        {
                            if (Time.realtimeSinceStartup - inicio >= 2.4f)
                                break;
                            hud.SetBattleMessage(fala, PrioridadeFala);
                        }
                        yield return null;
                    }
                    if (!PodeFalar(combate))
                        yield break;
                }
                if (ultima)
                {
                    DialogoUnidadeZero.Marcar(DialogoUnidadeZero.Rendicao);
                    hud.FF9BMenu_EnableMenu(false);
                    combate.btl_seq = FF9StateBattleSystem.SEQ_MENU_OFF_VICTORY_WITH_ENEMY;
                    combate.btl_phase = FF9StateBattleSystem.PHASE_MENU_OFF;
                    btl_cmd.KillAllCommand(combate);
                }
            }
            finally
            {
                if (PodeFalar(combate))
                {
                    vivi.bi.atb = atbVivi;
                    unidade.bi.atb = atbUnidade;
                }
                DialogoUnidadeZero.EmConversa = false;
            }
        }
    }
}
