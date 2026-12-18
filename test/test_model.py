import h5py
import numpy as np
import pytest

from porescene.model import (
    PoreNetwork,
    PoreNetworkQuantity,
    PoreNetworkState,
    StateVariableMap,
)
from porescene.utility import InterpolationType

N_P = 4
N_T = 5
N_STATES = 3
TIMES = np.array([0.0, 1.0, 3.0])  # irregular spacing on purpose


def _write_mat(pth, with_eqs=True):
    """Writes a tiny synthetic MATLAB v7.3 (.mat/HDF5) file with a small network."""
    rng = np.random.default_rng(42)
    with h5py.File(pth, "w") as f:
        f["L_sample_x"] = 1e-4
        f["L_sample_y"] = 2e-4
        f["L_sample_z"] = 3e-4
        f["pos_p"] = rng.random((3, N_P)) * 1e-4  # (3, n_pores), transposed on import
        f["r_p"] = np.full(N_P, 5e-6)
        if with_eqs:
            f["r_p_eqs"] = np.full(N_P, 7e-6)
        f["r_t"] = np.full(N_T, 2e-6)
        f["tnp"] = np.array([[1, 2, 3, 4, 1], [2, 3, 4, 1, 3]])  # 1-based MATLAB indices
        f["cn_p"] = np.array([1, 2, 3, 2])
        f["T_pores"] = np.arange(N_STATES * N_P, dtype=float).reshape(N_STATES, N_P)
        f["t_nwk"] = TIMES


VARS_NWK = {
    "length_x": "L_sample_x",
    "length_y": "L_sample_y",
    "length_z": "L_sample_z",
    "pore_position": "pos_p",
    "pore_radius": "r_p",
    "throat_radius": "r_t",
    "throat_neighboring_pores": "tnp",
    "pore_coordination_number": "cn_p",
}


def _state_map():
    svm = StateVariableMap("temperature")
    svm.variable_sphere = "T_pores"
    return [svm]


# =============================================================================
# bare PoreNetwork


def test_bare_network_initializes_every_attribute_to_none():
    pn = PoreNetwork()
    for attr in (
        "length_x",
        "length_y",
        "length_z",
        "pore_position",
        "pore_radius",
        "throat_radius",
        "throat_radius_top",
        "throat_length",
        "throat_neighboring_pores",
        "pore_neighboring_pores",
        "pore_coordination_number",
        "throat_coordination_number",
        "pores_top",
        "pores_bottom",
        "pores_left",
        "pores_right",
        "pores_front",
        "pores_back",
        "pore_position_top",
        "pore_position_bottom",
        "pore_position_left",
        "pore_position_right",
        "pore_position_front",
        "pore_position_back",
    ):
        assert getattr(pn, attr) is None, attr
    assert pn.states == []


def test_bare_network_is_usable():
    pn = PoreNetwork()
    assert pn.throat_count(top=True) == 0
    assert pn.pore_count == 0
    assert pn.extent.shape == (3,)
    assert len(pn) == 0
    assert not pn.has_time_points
    assert str(pn)  # must not raise


# =============================================================================
# from_mat


def test_from_mat_with_full_map(tmp_path):
    pth = tmp_path / "nwk.mat"
    _write_mat(pth, with_eqs=False)
    pn = PoreNetwork.from_mat(pth, VARS_NWK)
    assert pn.length_x == pytest.approx(1e-4)
    assert pn.pore_position.shape == (N_P, 3)
    np.testing.assert_allclose(pn.pore_radius, 5e-6)
    np.testing.assert_allclose(pn.throat_radius, 2e-6)
    # MATLAB 1-based indices become 0-based, stored as (n_throats, 2)
    assert pn.throat_neighboring_pores.shape == (N_T, 2)
    np.testing.assert_array_equal(pn.throat_neighboring_pores[:, 0], [0, 1, 2, 3, 0])


def test_load_states_from_mat_rejects_unknown_variable(tmp_path):
    pth = tmp_path / "nwk.mat"
    _write_mat(pth)
    pn = PoreNetwork()
    svm = StateVariableMap("temperature")
    svm.variable_sphere = "does_not_exist"
    with pytest.raises(ValueError, match="does_not_exist"):
        pn.load_states_from_mat(pth, [svm], [0])


# =============================================================================
# state_at


def _network_with_quantity(mode):
    pn = PoreNetwork()
    for i, t in enumerate(TIMES):
        st = PoreNetworkState(no=i, time_point=t)
        q = PoreNetworkQuantity("temp", mode)
        q.set_data(np.array([float(i)]), None)
        st.add_quantity(q)
        pn.add_state(st)
    return pn


def test_state_at_previous_holds_the_earlier_state():
    pn = _network_with_quantity(InterpolationType.PREVIOUS)
    st = pn.state_at(0.5)
    assert st.time_point == 0.5
    assert st.no == 0
    assert st.get_quantity("temp").pore_values[0] == 0.0


def test_state_at_nearest_picks_the_closer_state():
    pn = _network_with_quantity(InterpolationType.NEAREST)
    assert pn.state_at(0.4).get_quantity("temp").pore_values[0] == 0.0
    assert pn.state_at(0.6).get_quantity("temp").pore_values[0] == 1.0


def test_state_at_linear_blends():
    pn = _network_with_quantity(InterpolationType.LINEAR)
    assert pn.state_at(0.5).get_quantity("temp").pore_values[0] == pytest.approx(0.5)
    # TIMES are irregular: t=2 lies between 1 and 3, halfway
    assert pn.state_at(2.0).get_quantity("temp").pore_values[0] == pytest.approx(1.5)


def test_state_at_clamps_outside_the_sampled_range():
    pn = _network_with_quantity(InterpolationType.LINEAR)
    assert pn.state_at(-5.0).no == 0
    assert pn.state_at(100.0).no == 2
    assert pn.state_at(-5.0).time_point == -5.0


def test_state_at_without_states_raises():
    with pytest.raises(ValueError, match="no states"):
        PoreNetwork().state_at(1.0)


# =============================================================================
# frame_times / frames


def test_frame_times_default_spans_the_whole_axis():
    pn = _network_with_quantity(InterpolationType.PREVIOUS)
    times = pn.frame_times(fps=2)
    assert times[0] == 0.0
    assert times[-1] == pytest.approx(3.0)
    assert np.all(np.diff(times) == pytest.approx(0.5))


def test_frame_times_with_duration_spreads_over_exactly_n_frames():
    pn = _network_with_quantity(InterpolationType.PREVIOUS)
    times = pn.frame_times(fps=30, duration=2.0)
    assert len(times) == 60
    assert times[0] == 0.0
    assert times[-1] == pytest.approx(3.0)


def test_frame_times_clamps_to_t_start_and_t_end():
    pn = _network_with_quantity(InterpolationType.PREVIOUS)
    times = pn.frame_times(fps=2, t_start=1.0, t_end=2.0)
    assert times[0] == 1.0
    assert times[-1] == pytest.approx(2.0)


def test_frame_times_rejects_bad_arguments():
    pn = _network_with_quantity(InterpolationType.PREVIOUS)
    with pytest.raises(ValueError, match="duration.*speed"):
        pn.frame_times(duration=1.0, speed=2.0)
    with pytest.raises(ValueError, match="fps"):
        pn.frame_times(fps=0)
    with pytest.raises(ValueError, match="t_end"):
        pn.frame_times(t_start=2.0, t_end=1.0)
    with pytest.raises(ValueError, match="without states"):
        PoreNetwork().frame_times()


def test_frames_yields_one_state_per_frame_time():
    pn = _network_with_quantity(InterpolationType.PREVIOUS)
    frames = list(pn.frames(fps=2, t_start=0.0, t_end=1.0))
    assert len(frames) == 3
    assert all(isinstance(f, PoreNetworkState) for f in frames)
