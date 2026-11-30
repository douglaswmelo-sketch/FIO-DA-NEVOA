using System;
using System.IO;
using FioDaNevoa.Batalhas;
using UnityEngine;

internal static class RemodelarVertices
{
    private static void Main(string[] args)
    {
        using (var entrada = new BinaryReader(File.OpenRead(args[0])))
        using (var saida = new BinaryWriter(File.Create(args[1])))
        {
            while (entrada.BaseStream.Position < entrada.BaseStream.Length)
            {
                Vector3 original = Ler(entrada);
                Vector3 forma = original;
                for (int i = 0; i < 4; i++)
                {
                    int regiao = FormaGlin.EscolherRegiao(entrada.ReadString());
                    Vector3 pivo = Ler(entrada);
                    float peso = entrada.ReadSingle();
                    forma += (FormaGlin.DeformarPorOsso(original, regiao, pivo) - original) * peso;
                }
                saida.Write(forma.x);
                saida.Write(forma.y);
                saida.Write(forma.z);
            }
        }
    }

    private static Vector3 Ler(BinaryReader arquivo)
    {
        return new Vector3(arquivo.ReadSingle(), arquivo.ReadSingle(), arquivo.ReadSingle());
    }
}
