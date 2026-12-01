using System;
using UnityEngine;

namespace FioDaNevoa.Batalhas
{
    internal static class FormaGlin
    {
        private const int Copa = 1;
        private const int Torso = 2;
        private const int Braco = 3;
        private const int Manga = 4;
        private const int Luva = 5;
        private const int Quadril = 6;
        private const int Coxa = 7;
        private const int Perna = 8;
        private const int Bota = 9;
        private const int Costas = 10;

        private static readonly Mesh[] MalhasDoGlin = new Mesh[2];

        internal static void Aplicar(GameObject modelo)
        {
            if (modelo == null)
                return;

            foreach (SkinnedMeshRenderer renderer in modelo.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                Mesh origem = renderer.sharedMesh;
                if (origem == null || (origem.vertexCount != 432 && origem.vertexCount != 1348) ||
                    origem.name.EndsWith("_Glin", StringComparison.Ordinal))
                    continue;

                int indice = origem.vertexCount == 432 ? 0 : 1;
                Mesh destino = MalhasDoGlin[indice];
                if (destino == null)
                {
                    destino = Remodelar(origem, renderer.bones);
                    if (destino == null)
                        continue;
                    MalhasDoGlin[indice] = destino;
                }

                // As animações continuam lendo o mesmo esqueleto, os mesmos pesos e bind poses.
                renderer.sharedMesh = destino;
                Bounds limites = renderer.localBounds;
                limites.Encapsulate(destino.bounds.min);
                limites.Encapsulate(destino.bounds.max);
                renderer.localBounds = limites;
            }
        }

        private static Mesh Remodelar(Mesh origem, Transform[] ossos)
        {
            Vector3[] vertices = origem.vertices;
            BoneWeight[] pesos = origem.boneWeights;
            Matrix4x4[] poses = origem.bindposes;
            if (pesos.Length != vertices.Length || poses.Length != ossos.Length)
                return null;

            var regioes = new int[ossos.Length];
            var pivos = new Vector3[ossos.Length];
            for (int i = 0; i < ossos.Length; i++)
            {
                if (ossos[i] == null)
                    return null;
                regioes[i] = EscolherRegiao(ossos[i].name);
                pivos[i] = poses[i].inverse.MultiplyPoint3x4(Vector3.zero);
            }

            // As proporções são esculpidas no espaço de repouso do rig de Vivi.
            if (!Array.Exists(regioes, r => r == Copa) ||
                (origem.vertexCount == 1348 && !Array.Exists(regioes, r => r == Bota)))
                return null;

            var novo = new Vector3[vertices.Length];
            for (int i = 0; i < novo.Length; i++)
            {
                var peso = pesos[i];
                Vector3 p = vertices[i];
                novo[i] = p + Delta(p, peso.boneIndex0, peso.weight0, regioes, pivos)
                            + Delta(p, peso.boneIndex1, peso.weight1, regioes, pivos)
                            + Delta(p, peso.boneIndex2, peso.weight2, regioes, pivos)
                            + Delta(p, peso.boneIndex3, peso.weight3, regioes, pivos);
            }

            Mesh destino = UnityEngine.Object.Instantiate(origem) as Mesh;
            if (destino == null)
                return null;
            destino.name = origem.name + "_Glin";
            destino.vertices = novo;
            destino.RecalculateBounds();
            // Preserva as normais originais nas costuras UV. A luz do rig já segue os ossos.
            return destino;
        }

        private static Vector3 Delta(Vector3 p, int osso, float peso, int[] regioes, Vector3[] pivos)
        {
            if (!(peso > 0f) || (uint)osso >= (uint)regioes.Length)
                return Vector3.zero;
            return (DeformarPorOsso(p, regioes[osso], pivos[osso]) - p) * peso;
        }

        internal static int EscolherRegiao(string nome)
        {
            switch (nome)
            {
                case "bone007": case "bone008": case "bone009": case "bone010": case "bone011": return Copa;
                case "bone001": case "bone002": case "bone006": case "bone012": return Torso;
                case "bone003": case "bone013": return Braco;
                case "bone004": case "bone014": return Manga;
                case "bone005": case "bone015": case "bone016": return Luva;
                case "bone017": case "bone018": case "bone022": return Quadril;
                case "bone019": case "bone023": return Coxa;
                case "bone020": case "bone024": return Perna;
                case "bone021": case "bone025": return Bota;
                case "bone026": case "bone027": return Costas;
                default: return 0;
            }
        }

        internal static Vector3 DeformarPorOsso(Vector3 p, int regiao, Vector3 pivo)
        {
            float lado = Math.Abs(p.x);
            Vector3 forma = DeformarRegiao(p, regiao, pivo, lado);
            if (regiao == Copa || regiao == 0)
                return forma;

            // O encontro do peito com a manga atravessa vários ossos. A costura usa uma deformação comum.
            float costura = Suave(34f, 43f, lado) * (1f - Suave(52f, 70f, lado))
                * Suave(-188f, -167f, p.y) * (1f - Suave(-151f, -135f, p.y))
                * Suave(0f, 13f, p.z) * (1f - Suave(29f, 44f, p.z));
            Vector3 ombro = new Vector3(p.x * 0.91f, p.y, p.z * 0.91f);
            forma += (ombro - forma) * costura;
            return CaimentoDaTunica(p, forma, pivo, regiao, lado);
        }

        private static Vector3 CaimentoDaTunica(Vector3 p, Vector3 forma, Vector3 pivo, int regiao, float lado)
        {
            if (regiao == Manga)
            {
                Vector3 eixo = EixoBraco(pivo);
                Vector3 delta = p - pivo;
                float comprimento = Vector3.Dot(delta, eixo);
                Vector3 raio = delta - eixo * comprimento;
                float bocal = Suave(13f, 51f, comprimento) * (1f - Suave(58f, 75f, comprimento));
                forma += raio * (0.17f * bocal);
            }

            if (regiao == Bota)
                return forma;
            float tecido = regiao == Quadril || regiao == Coxa || regiao == Perna || regiao == Costas
                ? 1f : Suave(-112f, -92f, p.y) * (1f - Suave(81f, 100f, lado));

            // Cada painel da frente mantém o centro aberto. A faixa inferior perde força perto da sola.
            float barra = tecido * Suave(-162f, -115f, p.y) * (1f - Suave(-73f, -19f, p.y));
            float frente = (1f - Suave(-11f, 20f, p.z)) * Suave(19f, 44f, lado) * (1f - Suave(78f, 99f, lado));
            float costas = Suave(23f, 53f, p.z) * (1f - Suave(76f, 96f, lado));
            float painel = frente * barra;
            float lateral = p.x < 0f ? -1f : 1f;
            forma.x += lateral * 3.5f * painel;
            forma.y += barra * (18f * frente + 7f * costas);
            forma.z -= 3.5f * painel;
            return forma;
        }

        private static Vector3 DeformarRegiao(Vector3 p, int regiao, Vector3 pivo, float lado)
        {
            switch (regiao)
            {
                case Copa:
                    return Chapeu(p, lado);
                case Torso:
                    float cintura = 1f - Suave(18f, 68f, Math.Abs(p.y + 155f));
                    float gola = Suave(207f, 240f, -p.y) * Suave(15f, 41f, lado);
                    float golaCostas = Suave(215f, 242f, -p.y) * Suave(10f, 39f, p.z);
                    float ombro = Suave(29f, 57f, lado) * Suave(-195f, -161f, p.y) * Suave(0f, 20f, p.z);
                    // O painel do peito permanece plano sob o casaco. A gola abre nas laterais.
                    Vector3 tecido = new Vector3(p.x * (0.82f - 0.13f * cintura + 0.09f * gola),
                        p.y - 5f * gola, p.z * (0.73f + 0.14f * gola));
                    return tecido + (p - tecido) * Math.Max(golaCostas, 0.62f * ombro);
                case Braco:
                    return AfinarBraco(p, pivo, 0.67f);
                case Manga:
                    return AfinarBraco(p, pivo, 0.82f + 0.10f * Suave(116f, 140f, lado));
                case Luva:
                    return AfinarBraco(p, pivo, 0.71f);
                case Quadril:
                    float barra = Suave(-150f, -97f, p.y);
                    float painel = Suave(20f, 49f, lado) * (1f - Suave(-10f, 13f, p.z));
                    return new Vector3(p.x * (0.58f + 0.17f * painel + 0.04f * barra), p.y + 27f * painel * barra,
                        p.z * (0.59f + 0.13f * painel));
                case Coxa:
                    float bico = Suave(26f, 59f, lado) * (1f - Suave(-18f, 9f, p.z)) * (1f - Suave(-121f, -53f, p.y));
                    return new Vector3(pivo.x + (p.x - pivo.x) * (0.50f + 0.24f * bico), p.y + 37f * bico,
                        pivo.z + (p.z - pivo.z) * (0.56f + 0.13f * bico));
                case Perna:
                    return new Vector3(pivo.x + (p.x - pivo.x) * 0.59f, p.y,
                        pivo.z + (p.z - pivo.z) * 0.62f);
                case Bota:
                    return new Vector3(pivo.x + (p.x - pivo.x) * 0.80f, p.y,
                        pivo.z + (p.z - pivo.z) * 0.76f);
                case Costas:
                    float cauda = Suave(-140f, -70f, p.y) * Suave(26f, 73f, p.z);
                    return new Vector3(p.x * (0.73f + 0.08f * cauda), p.y + 15f * cauda, p.z * 0.72f);
                default:
                    return p;
            }
        }

        private static Vector3 Chapeu(Vector3 p, float lado)
        {
            float aba = Suave(30f, 74f, lado);
            float copa = Suave(270f, 396f, -p.y) * (1f - Suave(34f, 55f, lado));
            float ponta = Suave(42f, 137f, p.z) * Suave(217f, 300f, -p.y);
            float dobra = aba * (float)Math.Sin(0.8f + p.z / 26f + p.x / 38f);
            return new Vector3(p.x + 0.055f * p.x * aba + 33f * copa + 21f * ponta,
                p.y - 0.15f * p.x * aba + 6f * dobra + 23f * copa + 28f * ponta,
                p.z + 4f * dobra - 15f * copa - 17f * ponta);
        }

        private static Vector3 AfinarBraco(Vector3 p, Vector3 pivo, float largura)
        {
            // O eixo longitudinal permanece no lugar para alinhar a empunhadura e o cajado.
            Vector3 eixo = EixoBraco(pivo);
            Vector3 delta = p - pivo;
            Vector3 radial = delta - eixo * Vector3.Dot(delta, eixo);
            return p + radial * (largura - 1f);
        }

        private static Vector3 EixoBraco(Vector3 pivo)
        {
            return new Vector3(pivo.x < 0f ? -0.705f : 0.705f, 0.701f, 0.108f);
        }

        private static float Suave(float inicio, float fim, float valor)
        {
            float t = Math.Max(0f, Math.Min(1f, (valor - inicio) / (fim - inicio)));
            return t * t * (3f - 2f * t);
        }
    }
}
