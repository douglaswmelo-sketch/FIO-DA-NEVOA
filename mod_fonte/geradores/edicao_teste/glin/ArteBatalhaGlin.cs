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
                        Graphics.Blit(tinta, destino);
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

            tinta = new Texture2D(origem.width, origem.height, TextureFormat.RGBA32, origem.mipmapCount > 1)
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
            if (cor.a == 0 || maximo <= 23 || (r > 245 && b > 245 && g < 20))
                return cor;

            float luz = (0.26f * r + 0.59f * g + 0.15f * b) / 255f;
            bool vermelho = r > g * 1.42f && r > b * 1.34f && r > 42;
            if (chapeu)
            {
                bool olho = (u < 0.085f && (v < 0.092f || (v > 0.226f && v < 0.330f)))
                           || (u > 0.690f && v > 0.380f);
                if (olho || v > 0.625f)
                    return cor;
                if (vermelho && v > 0.455f && u < 0.685f)
                    return Tom(cor, luz * 1.38f, 199, 57, 37);
                return Tom(cor, luz * 1.14f, 251, 237, 208);
            }

            bool couro = (u < 0.36f && v > 0.62f && v < 0.88f && vermelho)
                         || (u < 0.27f && v < 0.128f && r > b + 12);
            if (couro)
                return Tom(cor, luz * 1.45f, 144, 93, 57);
            if (vermelho)
                return Tom(cor, luz * 1.43f, 197, 61, 42);

            bool tecido = (b > r + 7 && b > 30) || (g > r + 6 && g > 39);
            if (!tecido)
                return cor;

            float claro = 0.14f + luz * 1.16f;
            return Tom(cor, claro, 248, 232, 205);
        }

        private static Color32 Tom(Color32 cor, float luz, int r, int g, int b)
        {
            luz = Math.Min(1f, luz);
            return new Color32((byte)(r * luz), (byte)(g * luz), (byte)(b * luz), cor.a);
        }
    }
}
