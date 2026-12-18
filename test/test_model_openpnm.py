import numpy as np
import pytest

from porescene.model import PoreNetwork

# A square of four pores with one diagonal, in OpenPNM's property names. Pore 0 has
# three throats, pore 1 two, pore 2 three and pore 3 two.
N_P = 4
N_T = 5
CONNS = np.array([[0, 1], [1, 2], [2, 3], [3, 0], [0, 2]])


def _network(**overrides):
    """A plain-dict stand-in for an OpenPNM network, which is a dict as well."""
    net = {
        "pore.coords": np.array(
            [[0.5, 0.5, 0.5], [1.5, 0.5, 0.5], [1.5, 1.5, 0.5], [0.5, 1.5, 0.5]]
        )
        * 1e-4,
        "throat.conns": CONNS.copy(),
        "pore.diameter": np.full(N_P, 8e-5),
        "throat.diameter": np.full(N_T, 2e-5),
        "throat.length": np.full(N_T, 1e-4),
        "pore.left": np.array([True, False, False, True]),
        "pore.right": np.array([False, True, True, False]),
    }
    net.update(overrides)
    return {k: v for k, v in net.items() if v is not None}


# =============================================================================
# geometry


def test_from_openpnm_halves_diameters_into_radii():
    pn = PoreNetwork.from_openpnm(_network())
    np.testing.assert_allclose(pn.pore_radius, 4e-5)
    np.testing.assert_allclose(pn.throat_radius, 1e-5)
    assert pn.pore_count == N_P
    assert pn.throat_count() == N_T


def test_from_openpnm_keeps_positions_and_zero_based_connectivity():
    net = _network()
    pn = PoreNetwork.from_openpnm(net)
    # unlike from_mat, nothing is shifted by one, transposed or axis-swapped
    np.testing.assert_array_equal(pn.throat_neighboring_pores, CONNS)
    np.testing.assert_allclose(pn.pore_position, net["pore.coords"])
    assert pn.pore_position.shape == (N_P, 3)


def test_from_openpnm_reads_throat_length_when_present():
    pn = PoreNetwork.from_openpnm(_network())
    np.testing.assert_allclose(pn.throat_length, 1e-4)
    pn = PoreNetwork.from_openpnm(_network(**{"throat.length": None}))
    assert pn.throat_length is None


def test_from_openpnm_copies_instead_of_aliasing_the_network_arrays():
    net = _network()
    pn = PoreNetwork.from_openpnm(net)
    pn.pore_radius[0] = 1.0
    pn.pore_position[0, 0] = 1.0
    pn.throat_neighboring_pores[0, 0] = 3
    pn.throat_length[0] = 1.0
    assert net["pore.diameter"][0] == 8e-5
    assert net["pore.coords"][0, 0] == 0.5e-4
    assert net["throat.conns"][0, 0] == 0
    assert net["throat.length"][0] == 1e-4


# =============================================================================
# boundary labels


def test_from_openpnm_converts_label_masks_to_index_arrays():
    pn = PoreNetwork.from_openpnm(_network())
    np.testing.assert_array_equal(pn.pores_left, [0, 3])
    np.testing.assert_array_equal(pn.pores_right, [1, 2])
    # labels the network does not carry stay unset
    assert pn.pores_top is None
    assert pn.pores_bottom is None


# =============================================================================
# derived topology


def test_from_openpnm_counts_the_throats_meeting_at_each_pore():
    pn = PoreNetwork.from_openpnm(_network())
    np.testing.assert_array_equal(pn.pore_coordination_number, [3, 2, 3, 2])
    # per-throat coordination has no OpenPNM counterpart
    assert pn.throat_coordination_number is None


def test_from_openpnm_builds_the_neighbor_table_padded_with_minus_one():
    pn = PoreNetwork.from_openpnm(_network())
    pnp = pn.pore_neighboring_pores
    assert pnp.shape == (N_P, 3)  # widest row is the coordination number 3
    assert pnp.dtype.kind == "i"  # signed, so -1 is a usable pad value
    expected = [{1, 2, 3}, {0, 2}, {0, 1, 3}, {0, 2}]
    for row, want in zip(pnp, expected, strict=True):
        assert {int(p) for p in row if p >= 0} == want
        assert np.count_nonzero(row == -1) == 3 - len(want)


def test_from_openpnm_neighbor_table_agrees_with_the_coordination_number():
    pn = PoreNetwork.from_openpnm(_network())
    np.testing.assert_array_equal(
        (pn.pore_neighboring_pores >= 0).sum(axis=1), pn.pore_coordination_number
    )


def test_from_openpnm_keeps_isolated_pores():
    # pore 3 has no throat at all
    net = _network(
        **{"throat.conns": np.array([[0, 1], [1, 2]]), "throat.diameter": np.ones(2)}
    )
    pn = PoreNetwork.from_openpnm(net)
    np.testing.assert_array_equal(pn.pore_coordination_number, [1, 2, 1, 0])
    assert np.all(pn.pore_neighboring_pores[3] == -1)


def test_from_openpnm_accepts_a_network_without_throats():
    net = _network(
        **{"throat.conns": np.empty((0, 2), dtype=int), "throat.diameter": np.empty(0)}
    )
    pn = PoreNetwork.from_openpnm(net)
    np.testing.assert_array_equal(pn.pore_coordination_number, np.zeros(N_P))
    assert pn.pore_neighboring_pores.shape == (N_P, 0)
    assert pn.throat_count() == 0


# =============================================================================
# extent


def test_from_openpnm_uses_the_given_extent():
    pn = PoreNetwork.from_openpnm(_network(), extent=(2e-4, 3e-4, 1e-4))
    assert (pn.length_x, pn.length_y, pn.length_z) == (2e-4, 3e-4, 1e-4)
    np.testing.assert_allclose(pn.extent, [2e-4, 3e-4, 1e-4])


def test_from_openpnm_estimates_the_extent_from_the_pore_spheres():
    # pores reach 1.5e-4 + 4e-5 along x and y, 0.5e-4 + 4e-5 along z
    pn = PoreNetwork.from_openpnm(_network())
    np.testing.assert_allclose(pn.extent, [1.9e-4, 1.9e-4, 0.9e-4])


def test_from_openpnm_estimates_the_extent_without_radii():
    with pytest.warns(UserWarning):
        pn = PoreNetwork.from_openpnm(_network(**{"pore.diameter": None}))
    np.testing.assert_allclose(pn.extent, [1.5e-4, 1.5e-4, 0.5e-4])


def test_from_openpnm_estimated_extent_is_exact_when_pores_touch_the_faces():
    # a 3x3x3 cubic network of spacing s has pores at (i + 0.5) s, so with diameters
    # equal to the spacing the domain is 3 s wide
    s = 1e-4
    ijk = np.indices((3, 3, 3)).reshape(3, -1).T
    ids = np.arange(27).reshape(3, 3, 3)
    conns = np.concatenate(
        [
            np.c_[ids[:-1].ravel(), ids[1:].ravel()],
            np.c_[ids[:, :-1].ravel(), ids[:, 1:].ravel()],
            np.c_[ids[:, :, :-1].ravel(), ids[:, :, 1:].ravel()],
        ]
    )
    net = {
        "pore.coords": (ijk + 0.5) * s,
        "throat.conns": conns,
        "pore.diameter": np.full(27, s),
        "throat.diameter": np.full(len(conns), s / 4),
    }
    pn = PoreNetwork.from_openpnm(net)
    np.testing.assert_allclose(pn.extent, [3 * s] * 3)
    # an interior pore of a cubic network has six throats, a corner pore three
    assert pn.pore_coordination_number.max() == 6
    assert pn.pore_coordination_number.min() == 3


def test_from_openpnm_rejects_an_extent_of_the_wrong_length():
    with pytest.raises(ValueError, match="extent"):
        PoreNetwork.from_openpnm(_network(), extent=(1e-4, 1e-4))


# =============================================================================
# keys


def test_from_openpnm_keys_redirect_a_property():
    net = _network(**{"pore.equivalent_diameter": np.full(N_P, 2e-5)})
    pn = PoreNetwork.from_openpnm(net, keys={"pore_diameter": "pore.equivalent_diameter"})
    np.testing.assert_allclose(pn.pore_radius, 1e-5)
    # the other properties keep their defaults
    np.testing.assert_allclose(pn.throat_radius, 1e-5)
    np.testing.assert_array_equal(pn.pores_left, [0, 3])


def test_from_openpnm_keys_can_point_a_side_at_another_label():
    net = _network(**{"pore.xmin": np.array([False, True, False, False])})
    pn = PoreNetwork.from_openpnm(net, keys={"pores_left": "pore.xmin"})
    np.testing.assert_array_equal(pn.pores_left, [1])


# =============================================================================
# problems with the network


@pytest.mark.parametrize("missing", ["pore.coords", "throat.conns"])
def test_from_openpnm_requires_positions_and_connectivity(missing):
    with pytest.raises(ValueError, match=missing.replace(".", r"\.")):
        PoreNetwork.from_openpnm(_network(**{missing: None}))


@pytest.mark.parametrize(
    ("key", "bad"),
    [
        ("pore.coords", np.zeros((N_P, 2))),
        ("throat.conns", np.zeros((N_T, 3), dtype=int)),
    ],
)
def test_from_openpnm_rejects_unexpected_shapes(key, bad):
    with pytest.raises(ValueError, match=key.replace(".", r"\.")):
        PoreNetwork.from_openpnm(_network(**{key: bad}))


def test_from_openpnm_rejects_one_based_connectivity():
    # a MATLAB-style 1-based table names pore 4 in a network of four pores
    with pytest.raises(ValueError, match="0-based"):
        PoreNetwork.from_openpnm(_network(**{"throat.conns": CONNS + 1}))


@pytest.mark.parametrize(
    ("key", "attr"),
    [("pore.diameter", "pore_radius"), ("throat.diameter", "throat_radius")],
)
def test_from_openpnm_warns_about_missing_diameters(key, attr):
    with pytest.warns(UserWarning, match=attr):
        pn = PoreNetwork.from_openpnm(_network(**{key: None}))
    assert getattr(pn, attr) is None
    # the rest of the geometry is still imported
    assert pn.throat_neighboring_pores is not None


def test_from_openpnm_does_not_warn_for_a_complete_network(recwarn):
    PoreNetwork.from_openpnm(_network())
    assert not recwarn.list


def test_from_openpnm_result_is_usable_like_any_network():
    pn = PoreNetwork.from_openpnm(_network(), extent=(2e-4, 2e-4, 1e-4))
    assert len(pn) == 0  # no states are imported
    assert "200.0 x 200.0 x 100.0" in str(pn)


# =============================================================================
# the real thing


def test_from_openpnm_reads_a_real_openpnm_network():
    op = pytest.importorskip("openpnm")
    net = op.network.Cubic(shape=[3, 3, 3], spacing=1e-4)
    net["pore.diameter"] = 1e-4
    net["throat.diameter"] = 2e-5

    pn = PoreNetwork.from_openpnm(net)

    assert pn.pore_count == 27
    assert pn.throat_count() == len(net["throat.conns"]) == 54
    np.testing.assert_allclose(pn.pore_radius, 5e-5)
    np.testing.assert_allclose(pn.extent, [3e-4] * 3)
    np.testing.assert_array_equal(pn.throat_neighboring_pores, net["throat.conns"])
    np.testing.assert_array_equal(pn.pores_left, np.flatnonzero(net["pore.left"]))
    assert len(pn.pores_left) == 9
