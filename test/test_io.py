import numpy as np
import pytest

from porescene.io import mesh2obj, mesh2ply
from porescene.utility import Mesh

VERTICES = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 1.0, 0.0], [0.0, 1.0, 0.0]])
FACES = np.array([[0, 1, 2, 3]])


def _mesh(name="quad"):
    return Mesh(VERTICES.copy(), FACES.copy(), name=name)


def _read_obj(pth):
    """Minimal OBJ reader: returns {object name: (vertices, faces)} with 0-based faces."""
    objects = {}
    name, verts, faces = None, [], []
    offset = 0
    for line in pth.read_text(encoding="utf-8").splitlines():
        if line.startswith("o "):
            if name is not None:
                objects[name] = (np.array(verts), np.array(faces) - offset - 1)
            name, verts, faces = line[2:], [], []
            offset = len(objects) and sum(len(v) for v, _ in objects.values()) or 0
            offset = sum(len(v) for v, _ in objects.values())
        elif line.startswith("v "):
            verts.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("f "):
            faces.append([int(x) for x in line.split()[1:]])
    if name is not None:
        objects[name] = (np.array(verts), np.array(faces) - offset - 1)
    return objects


def _read_ply(pth, binary):
    """Minimal PLY reader for the subset PoreScene writes."""
    data = pth.read_bytes()
    end = data.index(b"end_header\n") + len(b"end_header\n")
    header = data[:end].decode("ascii")
    lines = header.splitlines()
    fmt = next(line for line in lines if line.startswith("format"))
    n_v = int(
        next(line for line in lines if line.startswith("element vertex")).split()[-1]
    )
    n_f = int(next(line for line in lines if line.startswith("element face")).split()[-1])
    if "binary_little_endian" in fmt:
        assert binary
        verts = np.frombuffer(data[end : end + n_v * 12], dtype="<f4").reshape(n_v, 3)
        rest = data[end + n_v * 12 :]
        faces = np.empty((n_f, 4), dtype=int)
        off = 0
        for i in range(n_f):
            count = np.frombuffer(rest[off : off + 1], dtype="u1")[0]
            assert count == 4
            faces[i] = np.frombuffer(rest[off + 1 : off + 1 + 16], dtype="<i4")
            off += 1 + 16
        return verts, faces
    verts, faces = [], []
    for line in data[end:].decode("ascii").splitlines():
        parts = line.split()
        if len(parts) == 3:
            verts.append([float(x) for x in parts])
        elif len(parts) == 5:
            faces.append([int(x) for x in parts[1:]])
    return np.array(verts), np.array(faces)


def test_mesh2obj_ascii_roundtrip(tmp_path):
    pth = mesh2obj(tmp_path / "m.obj", _mesh())
    objects = _read_obj(pth)
    assert list(objects) == ["quad"]
    verts, faces = objects["quad"]
    np.testing.assert_allclose(verts, VERTICES, atol=1e-9)
    np.testing.assert_array_equal(faces, FACES)


def test_mesh2obj_multiple_meshes_share_vertex_numbering(tmp_path):
    meshes = {2: _mesh("second"), 1: _mesh("first")}
    pth = mesh2obj(tmp_path / "m.obj", meshes)
    objects = _read_obj(pth)
    # mapping keys are written in ascending order
    assert list(objects) == ["first", "second"]
    for name in objects:
        verts, faces = objects[name]
        np.testing.assert_allclose(verts, VERTICES, atol=1e-9)
        np.testing.assert_array_equal(faces, FACES)


def test_mesh2obj_rejects_bad_shapes(tmp_path):
    bad = Mesh(np.zeros((4, 2)), FACES)
    with pytest.raises(ValueError, match="vertices"):
        mesh2obj(tmp_path / "m.obj", bad)


@pytest.mark.parametrize("binary", [True, False])
def test_mesh2ply_roundtrip(tmp_path, binary):
    pth = mesh2ply(tmp_path / "m.ply", _mesh(), binary=binary)
    verts, faces = _read_ply(pth, binary)
    np.testing.assert_allclose(verts, VERTICES, atol=1e-6)
    np.testing.assert_array_equal(faces, FACES)
    assert "comment name quad" in pth.read_bytes()[:200].decode("ascii", "replace")


def test_mesh2ply_binary_is_smaller_than_ascii(tmp_path):
    rng = np.random.default_rng(0)
    big = Mesh(rng.random((2000, 3)), np.arange(1998).reshape(-1, 3), name="big")
    pth_bin = mesh2ply(tmp_path / "b.ply", big, binary=True)
    pth_asc = mesh2ply(tmp_path / "a.ply", big, binary=False)
    assert pth_bin.stat().st_size < pth_asc.stat().st_size
