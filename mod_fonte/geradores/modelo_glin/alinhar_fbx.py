"""Alinha um FBX de campo do Hades às coordenadas das animações nativas."""

import struct
import zlib

from malha_campo import HEADER, children, gravar_vertices, props, siblings


def array_property(data, node, values):
    tag = data[node.properties:node.properties + 1]
    format_by_tag = {b"d": "d", b"i": "i", b"f": "f"}
    packed = struct.pack(f"<{len(values)}{format_by_tag[tag]}", *values)
    compressed = zlib.compress(packed)
    return tag + struct.pack("<III", len(values), 1, len(compressed)) + compressed


def winding(indices):
    if len(indices) % 3:
        raise ValueError("O FBX de campo precisa estar triangulado")
    result = []
    for a, b, c in zip(indices[::3], indices[1::3], indices[2::3], strict=True):
        if a < 0 or b < 0 or c >= 0:
            raise ValueError("Polígono fora da convenção FBX do Hades")
        result.extend((a, -c - 1, -b - 1))
    return result


def translate_negated(data, node):
    change = bytearray(data[node.properties:node.children])
    offsets = tuple(range(len(change) - 27, len(change), 9))
    for offset in offsets:
        if change[offset:offset + 1] != b"D":
            raise ValueError("A translação do FBX não usa três doubles")
        value, = struct.unpack_from("<d", change, offset + 1)
        struct.pack_into("<d", change, offset + 1, -value)
    return bytes(change)


def geometry_in_native_pose(values):
    if len(values) % 3:
        raise ValueError("Esperados vetores XYZ")
    # O modelo nativo usa uma rotação de 180 graus em X nas bindposes.
    # O importador as recalcula, daí a correção também na geometria.
    return [-value if index % 3 == 0 else value for index, value in enumerate(values)]


def alinhar_fbx(data):
    # O Hades inverte os três eixos do modelo exportado. O importador de campo
    # usa esses valores diretamente, enquanto os clipes nativos usam a base Unity.
    if not data.startswith(HEADER) or struct.unpack_from("<I", data, len(HEADER))[0] != 7700:
        raise ValueError("Esperado FBX binário 7700")
    top = {node.name: node for node in siblings(data, 27)}
    changes = []
    for entity in children(data, top[b"Objects"]):
        if entity.name == b"Geometry":
            for part in children(data, entity):
                if part.name in (b"Vertices", b"PolygonVertexIndex"):
                    values, = props(data, part)
                    corrected = winding(values) if part.name == b"PolygonVertexIndex" else geometry_in_native_pose(values)
                    changes.append((part, array_property(data, part, corrected)))
                if part.name in (b"LayerElementNormal", b"LayerElementTangent"):
                    for directions in children(data, part):
                        if directions.name in (b"Normals", b"Tangents"):
                            values, = props(data, directions)
                            changes.append((directions, array_property(data, directions, geometry_in_native_pose(values))))
        if entity.name == b"Model":
            for part in children(data, entity):
                if part.name != b"Properties70":
                    continue
                for prop in children(data, part):
                    if prop.name == b"P" and next(props(data, prop)) == b"Lcl Translation":
                        changes.append((prop, translate_negated(data, prop)))
        if entity.name == b"Deformer":
            for part in children(data, entity):
                if part.name in (b"Transform", b"TransformLink", b"TransformAssociateModel"):
                    values, = props(data, part)
                    if len(values) != 16:
                        raise ValueError("Matriz de vínculo FBX inesperada")
                    translation = {3, 7, 11, 12, 13, 14}
                    corrected = [-v if i in translation else v for i, v in enumerate(values)]
                    changes.append((part, array_property(data, part, corrected)))
    if not changes:
        raise ValueError("O FBX não contém modelo de campo")
    return gravar_vertices(data, sorted(changes, key=lambda entry: entry[0].start))
