using System;
using System.Collections.Generic;
using UnityEngine;

namespace FioDaNevoa.Batalhas
{
    // Repinta somente os materiais instanciados do Glin. O jogo fornece o rig e os UVs.
    internal static class ArteBatalhaGlin
    {
        private const int PersonagemGlin = 10;
        private const int CenarioDoMod = 12000;
        private const string AtlasChapeu = "5415_0";
        private const string AtlasRoupa = "5415_1";
        private static readonly Texture2D[] Texturas = new Texture2D[2];
        private static readonly Color32 CremeSombra = new Color32(137, 102, 72, 255);
        private static readonly Color32 CremeLuz = new Color32(253, 236, 207, 255);
        private static readonly Color32 VermelhoSombra = new Color32(105, 35, 27, 255);
        private static readonly Color32 VermelhoLuz = new Color32(207, 72, 55, 255);
        private static bool avisoRegistrado;

        internal static void Aplicar()
        {
            if (FF9StateSystem.EventState.ScenarioCounter < CenarioDoMod)
                return;

            for (BTL_DATA combatente = FF9StateSystem.Battle.FF9Battle.btl_list.next;
                 combatente != null; combatente = combatente.next)
            {
                if (combatente.bi.player == 0 || combatente.bi.slot_no != PersonagemGlin)
                    continue;

                try
                {
#if FORMA_GLIN
                    FormaGlin.Aplicar(combatente.originalGo);
                    FormaGlin.Aplicar(combatente.tranceGo);
#endif
                    PintarModelo(combatente.originalGo, combatente.texanimptr);
                    PintarModelo(combatente.tranceGo, combatente.tranceTexanimptr);
                }
                catch (Exception erro)
                {
                    if (!avisoRegistrado)
                        Debug.LogWarning("[O Fio da Névoa] Não foi possível aplicar a roupa de Glin: " + erro.Message);
                    avisoRegistrado = true;
                }
                return;
            }
        }

        private static void PintarModelo(GameObject modelo, GEOTEXHEADER animacao)
        {
            if (modelo == null)
                return;

            // As superfícies animadas usam um RenderTexture, alimentado pelos atlas do próprio ator.
            if (animacao != null && animacao.TextureMapping.Count != 0)
            {
                foreach (int indice in new List<int>(animacao.TextureMapping.Keys))
                {
                    Texture2D tinta = PintarAtlas(animacao.TextureMapping[indice] as Texture2D);
                    if (tinta == null)
                        continue;
                    animacao.TextureMapping[indice] = tinta;
                    RenderTexture destino;
                    if (animacao.RenderTexMapping.TryGetValue(indice, out destino))
                    {
                        RenderTexture anterior = RenderTexture.active;
                        try { Graphics.Blit(tinta, destino); }
                        finally { RenderTexture.active = anterior; }
                    }
                }
            }

            // Instancia os materiais pelo renderer. O atlas de Vivi e suas outras instâncias ficam intactos.
            foreach (SkinnedMeshRenderer malha in modelo.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                foreach (Material material in malha.materials)
                {
                    Texture2D tinta = PintarAtlas(material.mainTexture as Texture2D);
                    if (tinta != null)
                        material.mainTexture = tinta;
                }
            }
        }

        private static Texture2D PintarAtlas(Texture2D origem)
        {
            if (origem == null || (origem.name != AtlasChapeu && origem.name != AtlasRoupa))
                return null;
            bool chapeu = origem.name == AtlasChapeu;
            int indice = chapeu ? 0 : 1;
            Texture2D tinta = Texturas[indice];
            if (tinta != null && tinta.width == origem.width && tinta.height == origem.height)
                return tinta;

            tinta = new Texture2D(origem.width, origem.height, TextureFormat.ARGB32, origem.mipmapCount > 1)
            {
                name = origem.name,
                filterMode = origem.filterMode,
                wrapMode = origem.wrapMode,
                anisoLevel = origem.anisoLevel,
                mipMapBias = origem.mipMapBias,
            };
            try
            {
                Color32[] pixels = LerAtlas(origem, tinta);
                for (int y = 0; y < tinta.height; y++)
                {
                    float v = (tinta.height - y - 0.5f) / tinta.height;
                    for (int x = 0; x < tinta.width; x++)
                    {
                        int posicao = y * tinta.width + x;
                        pixels[posicao] = PintarPixel(pixels[posicao], chapeu, (x + 0.5f) / tinta.width, v);
                    }
                }
                tinta.SetPixels32(pixels);
                tinta.Apply(true, true);
            }
            catch
            {
                UnityEngine.Object.Destroy(tinta);
                throw;
            }
            if (Texturas[indice] != null)
                UnityEngine.Object.Destroy(Texturas[indice]);
            Texturas[indice] = tinta;
            return tinta;
        }

        private static Color32[] LerAtlas(Texture2D origem, Texture2D copia)
        {
            RenderTexture buffer = RenderTexture.GetTemporary(origem.width, origem.height, 0, RenderTextureFormat.ARGB32);
            RenderTexture anterior = RenderTexture.active;
            try
            {
                Graphics.Blit(origem, buffer);
                RenderTexture.active = buffer;
                copia.ReadPixels(new Rect(0, 0, origem.width, origem.height), 0, 0, false);
                return copia.GetPixels32();
            }
            finally
            {
                RenderTexture.active = anterior;
                RenderTexture.ReleaseTemporary(buffer);
            }
        }

        // Coordenadas normalizadas, medidas a partir do canto superior esquerdo dos dois atlas.
        internal static Color32 PintarPixel(Color32 cor, bool chapeu, float u, float v)
        {
            int r = cor.r;
            int g = cor.g;
            int b = cor.b;
            int maximo = Math.Max(r, Math.Max(g, b));
            if (cor.a == 0 || (r > 245 && b > 245 && g < 20))
                return cor;

            float luz = (0.26f * r + 0.59f * g + 0.15f * b) / 255f;
            bool vermelho = r > g * 1.42f && r > b * 1.34f && r > 42;
            if (chapeu)
            {
                return PintarChapeu(cor, luz, vermelho, maximo, u, v);
            }

            if (u < 0.153f && v > 0.134f && v < 0.292f)
            {
                // O painel de linho no centro substitui a fivela do colete.
                float prega = 0.05f * (float)Math.Cos((u - 0.085f) * 90f);
                float borda = Suave(0.126f, 0.154f, v) * (1f - Suave(0.274f, 0.295f, v));
                return Creme(cor, 0.47f + prega + 0.10f * borda + 0.15f * luz);
            }

            float fechoU = (u - 0.862f) / 0.014f;
            float fechoV = (v - 0.217f) / 0.046f;
            float fecho = fechoU * fechoU + fechoV * fechoV;
            if (fecho <= 1f)
            {
                float brilho = (0.67f + luz * 0.43f + fechoU * 0.08f) * (fecho > 0.68f ? 0.74f : 1f);
                return Tom(cor, brilho, 239, 185, 96);
            }
            if (vermelho && u > 0.80f && u < 0.92f && v > 0.17f && v < 0.29f)
                return Tom(cor, 0.29f + luz * 0.85f, 125, 80, 57);

            bool tecido = (b > r + 7 && b > 30) || (g > r + 6 && g > 39);
            bool painelInterior = u > 0.024f && u < 0.278f && v > 0.306f && v < 0.596f;
            bool perneira = u > 0.015f && u < 0.286f && v > 0.869f;
            if (painelInterior || perneira)
            {
                Color32 calcas = Tom(cor, 0.40f + luz * 0.60f, 98, 81, 64);
                if (perneira || v > 0.474f)
                    return calcas;
                Color32 forro = Creme(cor, 0.48f + 0.25f * luz);
                return Gradiente(cor, forro, calcas, Suave(0.430f, 0.474f, v));
            }

            if (u < 0.345f && v > 0.644f && v < 0.867f)
                return Tom(cor, 0.28f + luz * 0.76f, 151, 104, 69);

            // Os dois recortes horizontais do colete nas costas recebem o mesmo linho do casaco.
            float costasAltas = Janela(u, 0.816f, 0.908f, 0.018f) * Janela(v, 0.414f, 0.692f, 0.026f);
            float costasMeio = Janela(u, 0.474f, 0.607f, 0.014f) * Janela(v, 0.026f, 0.283f, 0.022f);
            float costasBaixas = Suave(0.862f, 0.885f, u) * Suave(0.774f, 0.809f, v);
            float costura = Janela(u, 0.416f, 0.488f, 0.013f) * Janela(v, 0.018f, 0.118f, 0.016f);
            float costas = Math.Max(Math.Max(costasAltas, costasMeio), Math.Max(costasBaixas, costura));
            if (costas > 0f)
            {
                float eixoCostura = costasAltas > 0f ? 0.640f : costasBaixas > 0f ? 0.973f : costasMeio > 0f ? 0.071f : 0.062f;
                float prega = 1f - Suave(0.002f, 0.014f, Math.Abs(v - eixoCostura));
                float linho = 0.50f + 0.16f * luz - 0.037f * prega;
                return Creme(cor, luz + (linho - luz) * costas);
            }

            float bordaPunho = v + 0.52f * u;
            float eixoPunho = (v - 0.20f * u - 0.720f) / 0.044f;
            bool punho = u > 0.62f && u < 0.87f && v > 0.864f && v < 0.990f
                && bordaPunho > 1.278f && bordaPunho < 1.334f;
            if (punho)
            {
                if (bordaPunho < 1.325f && bordaPunho > 1.275f + 0.05f * Ponta(eixoPunho))
                    return Vermelho(cor, luz);
                return Creme(cor, 0.36f + 0.46f * luz);
            }

            float pisoFrente = 0.565f + 0.13f * (v - 0.36f);
            bool barraFrente = v > 0.339f && v < 0.488f && u > pisoFrente + 0.010f
                && u < pisoFrente + 0.081f - 0.071f * Ponta((v - 0.332f) / 0.051f);
            bool barraLado = v > 0.299f && v < 0.354f && u > 0.280f
                && u < 0.334f - 0.054f * Ponta((v - 0.296f) / 0.048f);
            bool barraCostas = v > 0.085f && v < 0.275f && u > 0.267f
                && u < 0.346f - 0.079f * Ponta((v - 0.085f) / 0.049f);
            if (barraFrente || barraLado || barraCostas)
                return Vermelho(cor, luz);

            if (maximo <= 23)
                return cor;
            if (vermelho || (u < 0.27f && v < 0.126f && r > b + 12))
                return Tom(cor, 0.39f + luz * 0.88f, 145, 99, 64);
            return tecido || r - b < 43 ? Creme(cor, luz) : cor;
        }

        private static Color32 PintarChapeu(Color32 cor, float luz, bool vermelho, int maximo, float u, float v)
        {
            bool olhos = (u < 0.085f && (v < 0.092f || (v > 0.226f && v < 0.330f)))
                || (u > 0.690f && v > 0.380f);
            if (olhos || maximo <= 23)
                return cor;
            float centro = Math.Abs(u - 0.337f);
            bool faixa = u > 0.19f && u < 0.49f && v > 0.515f - 0.40f * centro && v < 0.604f - 0.20f * centro;
            if (faixa || (vermelho && v > 0.451f && v < 0.635f && u < 0.685f))
            {
                float x = (u - 0.371f) / 0.018f;
                float y = (v - 0.558f) / 0.030f;
                float raio = (float)Math.Sqrt(x * x + y * y);
                float flor = 0.48f + 0.32f * (float)Math.Cos(5.0 * Math.Atan2(y, x) - 0.5);
                if (raio < 0.20f)
                    return new Color32(218, 161, 82, cor.a);
                if (raio < flor)
                    return Creme(cor, 0.76f + y * 0.10f);
                return Vermelho(cor, 0.14f + luz * 0.84f);
            }
            if (u > 0.21f && u < 0.49f && v > 0.039f && v < 0.139f)
                return Tom(cor, 0.36f + luz, 145, 102, 69);
            return Creme(cor, luz);
        }

        private static Color32 Creme(Color32 cor, float luz)
        {
            return Gradiente(cor, CremeSombra, CremeLuz, (float)Math.Pow(Suave(0.04f, 0.91f, luz), 0.61));
        }

        private static Color32 Vermelho(Color32 cor, float luz)
        {
            return Gradiente(cor, VermelhoSombra, VermelhoLuz, (float)Math.Pow(Suave(0.04f, 0.84f, luz), 0.55));
        }

        private static Color32 Gradiente(Color32 cor, Color32 sombra, Color32 luz, float intensidade)
        {
            return new Color32((byte)(sombra.r + (luz.r - sombra.r) * intensidade),
                (byte)(sombra.g + (luz.g - sombra.g) * intensidade),
                (byte)(sombra.b + (luz.b - sombra.b) * intensidade), cor.a);
        }

        private static float Ponta(float volta)
        {
            return Math.Abs(volta - (float)Math.Floor(volta) - 0.5f) * 2f;
        }

        private static float Suave(float inicio, float fim, float valor)
        {
            float t = Math.Max(0f, Math.Min(1f, (valor - inicio) / (fim - inicio)));
            return t * t * (3f - 2f * t);
        }

        private static float Janela(float valor, float inicio, float fim, float borda)
        {
            return Suave(inicio, inicio + borda, valor) * (1f - Suave(fim - borda, fim, valor));
        }

        private static Color32 Tom(Color32 cor, float luz, int r, int g, int b)
        {
            luz = Math.Min(1f, luz);
            return new Color32((byte)(r * luz), (byte)(g * luz), (byte)(b * luz), cor.a);
        }
    }
}
