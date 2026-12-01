"""Pinta as vestes de Glin nos atlas UV do modelo de campo de 14950."""

from pathlib import Path
import shutil

import numpy as np
from PIL import Image, ImageFilter

from malha_campo import children, ler_geometria, props, siblings


CAMADA = 'OFioDaNevoaModeloGlin'
PASTA_MODELO = Path('StreamingAssets/assets/resources/Models/2/14950')
ATLAS_CAMPO = ('8_1.png', '8_0.png')
CLASSES = ('rosto', 'copa', 'casaco', 'braco', 'punho', 'luva', 'painel', 'calca', 'bota')
TIPOS = {
    1: 'casaco', 2: 'casaco', 3: 'braco', 4: 'punho', 5: 'luva', 6: 'casaco',
    7: 'rosto', 8: 'copa', 9: 'copa', 10: 'copa', 11: 'copa', 12: 'casaco',
    13: 'braco', 14: 'punho', 15: 'luva', 16: 'luva', 17: 'painel', 18: 'painel',
    19: 'calca', 20: 'calca', 21: 'bota', 22: 'painel', 23: 'calca', 24: 'calca',
    25: 'bota', 26: 'painel', 27: 'painel',
}


def triangulos(indices):
    face = []
    for indice in indices:
        face.append(indice if indice >= 0 else -indice - 1)
        if indice < 0:
            for pos in range(1, len(face) - 1):
                yield face[0], face[pos], face[pos + 1]
            face.clear()


def ler_atlas(fbx):
    data = fbx.read_bytes()
    raiz = {elemento.name: elemento for elemento in siblings(data, 27)}
    objs = [n for n in children(data, raiz[b'Objects']) if n.name == b'Geometry']
    dados = ler_geometria(data)
    saida = {}
    for atlas, objeto, (_, vertices, skin) in zip(ATLAS_CAMPO, objs, dados, strict=True):
        geom = {no.name: no for no in children(data, objeto)}
        secao_uv = {no.name: no for no in children(data, geom[b'LayerElementUV'])}
        if (next(props(data, secao_uv[b'MappingInformationType'])) != b'ByVertice' or
                next(props(data, secao_uv[b'ReferenceInformationType'])) != b'Direct'):
            raise ValueError(f'Mapeamento UV incompatível em {atlas}.')
        uv = np.asarray(next(props(data, secao_uv[b'UV'])), dtype=float).reshape(-1, 2)
        tr = np.asarray(list(triangulos(next(props(data, geom[b'PolygonVertexIndex'])))), dtype=int)
        classes = np.zeros((len(skin), len(CLASSES)))
        for vertex, slots in enumerate(skin):
            for osso, _, _, _, peso in slots:
                classe = TIPOS[int(osso[4:])]
                classes[vertex, CLASSES.index(classe)] += peso
        saida[atlas] = np.asarray(vertices).reshape(-1, 3), uv, tr, classes
    return saida


def rasterizar(malha, tamanho):
    xyz, uv, tr, grupos = malha
    largura, altura = tamanho
    uv = uv.copy()
    uv[:, 1] = 1 - uv[:, 1]
    uv *= (largura, altura)
    posicoes = np.zeros((altura, largura, 3))
    classes = np.zeros((altura, largura, len(CLASSES)))
    cobertura = np.zeros((altura, largura), dtype=bool)
    for face in tr:
        a, b, c = uv[face]
        x0, y0 = np.maximum(np.floor([a, b, c]).min(axis=0), 0).astype(int)
        x1, y1 = np.minimum(np.ceil([a, b, c]).max(axis=0), (largura - 1, altura - 1)).astype(int)
        matriz = np.stack((b - a, c - a), axis=-1)
        if abs(np.linalg.det(matriz)) < .001:
            continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        restos = np.stack((xx + .5 - a[0], yy + .5 - a[1]), axis=-1) @ np.linalg.inv(matriz).T
        pesos = np.concatenate((1 - restos.sum(axis=-1, keepdims=True), restos), axis=-1)
        dentro = (pesos > -.00001).all(axis=-1)
        ix, iy = xx[dentro], yy[dentro]
        blends = pesos[dentro] @ grupos[face]
        # As duas faces de painéis dobrados compartilham alguns pixels no tecido.
        # O primeiro triângulo conserva a posição e todos contribuem para a máscara do material.
        novo = ~cobertura[iy, ix]
        posicoes[iy[novo], ix[novo]] = (pesos[dentro] @ xyz[face])[novo]
        classes[iy, ix] = np.maximum(classes[iy, ix], blends)
        cobertura[iy, ix] = True
    return posicoes, classes, cobertura


def curva(luz, amostras):
    eixos = [par[0] for par in amostras]
    return np.stack([np.interp(luz, eixos, [par[1][i] for par in amostras]) for i in range(3)], axis=-1)


def pontas(coordenada, altura, n, base, alt, largura=.47):
    u = np.abs((coordenada * n + .5) % 1 - .5)
    v = (altura - base) / alt
    return (v >= 0) & (v < 1) & (u < largura * (1 - v))


def pintar(imagem, posicoes, categorias, area, nome):
    original = np.asarray(imagem, dtype=float)
    original_rgb = original[..., :3]
    luz = original_rgb @ np.array([.245, .642, .113])
    r, g, b = np.moveaxis(original_rgb, -1, 0)
    x, y, z = np.moveaxis(posicoes, -1, 0)
    pesos = {nome: categorias[..., i] for i, nome in enumerate(CLASSES)}
    fundo = ((r > 245) & (g < 20) & (b > 245)) | (original[..., 3] == 0)
    preto = luz < 32
    amarelo = (r > 123) & (g > 74) & (b < 115) & (g > r * .59) & (pesos['rosto'] > .24)
    # Neste atlas, o olho dourado ocupa uma ilha isolada do tecido.
    if nome == '8_1.png':
        yy, xx = np.ogrid[:imagem.height, :imagem.width]
        amarelo |= ((xx > 467) & (xx < 502) & (yy > 177) & (yy < 202) & (r > 110) & (g > 65))
    protecao = fundo | preto | amarelo
    quente = (r > g * 1.40) & (r > b * 1.35) & (r > 52)
    frio = (g > r * 1.06) | (b > r * 1.05)
    couro = (pesos['luva'] + pesos['bota'] > .58)
    bainha = (pesos['painel'] > .27) & (z < -16) & (y > -125) & (y < -38) & (abs(x) > 17)
    roupa = (pesos['casaco'] + pesos['braco'] + pesos['punho'] + pesos['painel'] > .51) | bainha
    chapeu = (pesos['copa'] > .50) | ((pesos['rosto'] > .39) & (luz > 78) & ~amarelo)
    parte_clara = (roupa | chapeu) & area & ~protecao & ~couro

    # A luminância mantém rugas e volume do atlas. Valores dos pigmentos vêm da prancha de Glin.
    marfim = curva(luz, [(0, (47, 31, 24)), (44, (104, 79, 57)), (102, (177, 144, 109)),
                        (158, (224, 195, 154)), (212, (245, 225, 186)), (255, (255, 242, 211))])
    vermelho = curva(luz, [(0, (54, 20, 14)), (43, (94, 31, 23)), (95, (161, 51, 40)),
                           (151, (187, 61, 45)), (205, (201, 77, 58)), (255, (215, 96, 68))])
    marrom = curva(luz, [(0, (24, 16, 12)), (52, (78, 52, 36)), (102, (132, 91, 58)),
                         (158, (159, 118, 79)), (212, (187, 148, 105)), (255, (212, 170, 119))])
    calca = (pesos['calca'] > .58) & (y > -75) & area & ~bainha & ~protecao & ~couro
    pano_calca = curva(luz, [(0, (26, 20, 18)), (55, (64, 50, 41)), (118, (106, 88, 71)),
                             (180, (131, 112, 92)), (255, (159, 141, 117))])
    img = original_rgb.copy()
    img[parte_clara] = marfim[parte_clara]
    img[calca] = pano_calca[calca]
    img[couro & area & ~protecao] = marrom[couro & area & ~protecao]

    faixa = chapeu & quente & (y < -238) & parte_clara
    fecho = (pesos['casaco'] > .55) & (z < -13) & ((x / 9) ** 2 + ((y + 203) / 4.) ** 2 < 1)
    metal = curva(luz, [(0, (40, 23, 12)), (65, (118, 80, 40)), (130, (180, 127, 57)),
                       (205, (218, 171, 88)), (255, (249, 213, 130))])
    img[fecho & area & ~fundo] = metal[fecho & area & ~fundo]
    img[faixa] = vermelho[faixa]

    # A fivela antiga no abdômen vira uma dobra da abertura do casaco.
    abertura = (abs(x) < 14) & (y > -156) & (y < -120) & (z < -21) & area & roupa & ~fundo
    dobra = curva(np.maximum(luz, 112), [(0, (58, 40, 31)), (112, (170, 141, 108)),
                                         (178, (224, 196, 150)), (255, (255, 240, 207))])
    suavizar = np.clip((14 - abs(x)) / 4, 0., 1.) * np.clip((y + 156) / 5, 0., 1.) * np.clip((-120 - y) / 5, 0., 1.)
    img[abertura] = img[abertura] * (1. - suavizar[abertura, None]) + dobra[abertura] * suavizar[abertura, None]

    # Orlas: o padrão é calculado na superfície das mangas e dos painéis, antes da amostra do UV.
    punho = (pesos['punho'] > .47) & (abs(x) > 96) & (y > -159) & (y < -84) & ~couro & parte_clara
    arco = np.arctan2(z - 18, y + 120) / (2 * np.pi)
    manga_v = (121.0 - abs(x)) / 32.0
    tecido_punho = punho & pontas(arco, manga_v, 6, .12, .85)
    saia = (pesos['painel'] + pesos['calca'] * .35 > .25) & (abs(x) > 21) & (y > -105) & (y < -44) & parte_clara
    frente_costas = np.arctan2(x, abs(z + 5) + 16) / np.pi
    barra_v = (-y - 44) / 63
    tecido_barra = saia & pontas(frente_costas, barra_v, 7, .04, .86)
    bordado = tecido_punho | tecido_barra
    img[bordado] = vermelho[bordado]

    # As dobras frias que ficavam no contorno do tecido recebem o mesmo marfim do painel.
    halo = np.asarray(Image.fromarray(np.uint8(parte_clara) * 255).filter(ImageFilter.MaxFilter(5))) > 0
    borda = halo & frio & (luz > 40) & ~parte_clara & ~calca & ~couro & ~protecao
    img[borda] = marfim[borda]
    out = np.uint8(np.clip(np.concatenate((img, original[..., 3:]) , axis=-1), 0, 255) + .5)
    return Image.fromarray(out)


def editar(game: Path, package: Path, fbx: Path) -> None:
    origem = game / CAMADA / PASTA_MODELO
    if not origem.is_dir():
        raise ValueError('A edição de modelo de Glin (14950) precisa estar instalada.')
    malhas = ler_atlas(fbx)
    destino = package / PASTA_MODELO
    destino.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(fbx, destino / '14950.fbx')
    for nome, malha in malhas.items():
        with Image.open(origem / nome) as img:
            original = img.convert('RGBA')
        pos, categorias, area = rasterizar(malha, original.size)
        pintar(original, pos, categorias, area, nome).save(destino / nome)
