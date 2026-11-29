using System;
using System.IO;
using System.Threading;
using Memoria.Prime;
using UnityEngine;

namespace FioDaNevoa.Abertura
{
    // ScriptsLoader materializes the attributes of each type in an active mod DLL.
    // Register once there without occupying a battle or voice-acting overload.
    [AttributeUsage(AttributeTargets.Class, Inherited = false)]
    internal sealed class RegistrarAberturaAttribute : Attribute
    {
        public RegistrarAberturaAttribute()
        {
            AberturaVila.Registrar();
        }
    }

    [RegistrarAbertura]
    internal static class AberturaVila
    {
        private const int CampoDaAbertura = 70;
        private const int EstadoDoFilme = 246; // VAR_GenUInt8_246 (campo 70)
        private const byte Pedido = 1;
        private const byte EmExibicao = 2;
        private const byte Concluido = 3;
        private const string Filme = "FMVFioAbertura";
        private const string CaminhoAudio = "Sounds02/Movie_/" + Filme;
        private const int PrimeiroIdAudio = 0x6F210001;
        private const int DiscoReserva = 0;
        private const int IndiceReserva = 0;

        private static int registrado;
        private static byte[] campoAtivo;
        private static MBG_DEF slotAnterior;
        private static bool slotReservado;
        private static bool inicializado;
        private static bool reproducaoPedida;
        private static float prazo;

        internal static void Registrar()
        {
            if (Interlocked.Exchange(ref registrado, 1) == 0)
                GameLoopManager.Update += Atualizar;
        }

        private static void Atualizar()
        {
            try
            {
                var comum = FF9StateSystem.Common;
                if (comum == null || comum.FF9 == null || comum.FF9.fldMapNo != CampoDaAbertura)
                {
                    if (campoAtivo != null)
                        Terminar("mudança de campo", false);
                    return;
                }

                byte[] mapa = PersistenSingleton<EventEngine>.Instance.GetMapVar();
                if (mapa == null || mapa.Length <= EstadoDoFilme)
                    return;

                if (campoAtivo == null)
                {
                    if (mapa[EstadoDoFilme] == Pedido)
                        Preparar(mapa);
                    return;
                }
                if (!ReferenceEquals(campoAtivo, mapa) || mapa[EstadoDoFilme] != EmExibicao)
                {
                    Terminar("o evento avançou", false);
                    return;
                }

                int status = fldfmv.FF9FieldFMVSync() & 127;
                if (status == fldfmv.FLDFMV_STATUS_COMPLETE)
                {
                    Terminar("conclusão normal", true);
                    return;
                }
                if (Input.GetKeyDown(KeyCode.Escape))
                {
                    Terminar("pulada pelo jogador", false);
                    return;
                }
                if (Time.realtimeSinceStartup >= prazo)
                {
                    Terminar("reprodução sem resposta", false);
                    return;
                }
                if (!reproducaoPedida && status == fldfmv.FLDFMV_STATUS_INITIALIZED)
                {
                    fldfmv.FF9FieldFMVPlay();
                    reproducaoPedida = true;
                    prazo = Time.realtimeSinceStartup + MBG.Instance.movieMaterial.Duration + 15f;
                }
            }
            catch (Exception erro)
            {
                Log.Warning("[FioDaNevoa/Abertura] " + erro.Message);
                if (campoAtivo != null)
                    Terminar("falha do player", false);
            }
        }

        private static void Preparar(byte[] mapa)
        {
            campoAtivo = mapa;
            if (!MidiaPresente())
            {
                Terminar("mídia ausente ou inválida", false);
                return;
            }

            RegistrarAudio();
            slotAnterior = MBG.MBGDiscTable[DiscoReserva][IndiceReserva];
            if (slotAnterior.name != @"\SPARE\FMV090.STR;1")
            {
                Terminar("slot de vídeo compartilhado indisponível", false);
                return;
            }
            MBG.MBGDiscTable[DiscoReserva][IndiceReserva] = new MBG_DEF(Filme, 1, 0);
            slotReservado = true;
            fldfmv.FF9FieldFMVInit(fldfmv.ff9fieldfmv_fmvid(DiscoReserva, IndiceReserva), 1);
            inicializado = true;
            prazo = Time.realtimeSinceStartup + 8f;
            mapa[EstadoDoFilme] = EmExibicao;
            Log.Message("[FioDaNevoa/Abertura] vídeo preparado no campo 70");
        }

        private static bool MidiaPresente()
        {
            string scripts = Path.GetDirectoryName(typeof(AberturaVila).Assembly.Location);
            string recursos = Path.GetFullPath(Path.Combine(scripts, ".."));
            string video = Path.Combine(Path.Combine(recursos, "ma"), Filme + ".bytes");
            string audio = Path.Combine(Path.Combine(recursos, "Assets/Resources/Sounds"), CaminhoAudio + ".akb.bytes");
            return CabecalhoValido(video, "OggS", 64) && CabecalhoValido(audio, "AKB2", 304);
        }

        private static bool CabecalhoValido(string caminho, string assinatura, long tamanhoMinimo)
        {
            if (!File.Exists(caminho))
                return false;
            using (var arquivo = File.OpenRead(caminho))
            {
                if (arquivo.Length <= tamanhoMinimo)
                    return false;
                foreach (char byteEsperado in assinatura)
                    if (arquivo.ReadByte() != byteEsperado)
                        return false;
                return true;
            }
        }

        private static void RegistrarAudio()
        {
            if (SoundMetaData.MovieAudioStringIndex.ContainsKey(CaminhoAudio))
                return;
            int id = PrimeiroIdAudio;
            while (SoundMetaData.MovieAudioIndex.ContainsKey(id))
                id++;
            SoundMetaData.MovieAudioIndex.Add(id, CaminhoAudio);
            SoundMetaData.MovieAudioStringIndex.Add(CaminhoAudio, id);
        }

        private static void Terminar(string motivo, bool playerJaEncerrou)
        {
            byte[] mapa = campoAtivo;
            campoAtivo = null;
            try
            {
                if (inicializado && !playerJaEncerrou)
                    fldfmv.FF9FieldFMVShutdown();
                else if (!inicializado && slotReservado && !MBG.IsNull)
                    MBG.Instance.movieMaterial.Stop();
            }
            catch (Exception erro)
            {
                Log.Warning("[FioDaNevoa/Abertura] limpeza do player: " + erro.Message);
            }
            finally
            {
                if (slotReservado)
                    MBG.MBGDiscTable[DiscoReserva][IndiceReserva] = slotAnterior;
                slotReservado = false;
                inicializado = false;
                reproducaoPedida = false;
                if (mapa != null && mapa[EstadoDoFilme] != 0)
                    mapa[EstadoDoFilme] = Concluido;
            }
            Log.Message("[FioDaNevoa/Abertura] " + motivo);
        }
    }
}
