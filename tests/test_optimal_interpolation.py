"""
Tests for JOVIAN-AP Optimal Interpolation.

These tests verify:
1. Preservation of an already-correct background field.
2. Correct analytical update for a single observation.
3. Spatial propagation of observational information.
4. Influence of observation-error uncertainty.
5. Multi-variable state assimilation.
6. Observation residual calculation.
7. Input validation.
"""

import numpy as np
import pytest

from src.assimilation.optimal_interpolation import (
    OIConfig,
    optimal_interpolation,
    assimilate_state,
    observation_residual,
)


def test_constant_field_is_preserved():
    """An observation consistent with the background should not change it."""

    background = np.full((5, 5), 10.0)

    locations = np.array([
        [2.0, 2.0],
        [1.0, 3.0],
    ])

    observations = np.array([10.0, 10.0])

    analysis = optimal_interpolation(
        background,
        observations,
        locations,
    )

    np.testing.assert_allclose(
        analysis,
        background,
        atol=1e-10,
    )


def test_single_observation_analytical_update():
    """Check the OI update against the analytical one-observation result."""

    background = np.zeros((5, 5))

    observations = np.array([1.0])

    locations = np.array([
        [2.0, 2.0],
    ])

    config = OIConfig(
        background_error_std=2.0,
        observation_error_std=1.0,
        correlation_length=1.0,
    )

    analysis = optimal_interpolation(
        background,
        observations,
        locations,
        config=config,
    )

    # At the observation point:
    #
    # K = sigma_b^2 / (sigma_b^2 + sigma_o^2)
    #
    # K = 4 / (4 + 1) = 0.8

    assert analysis[2, 2] == pytest.approx(
        0.8,
        abs=1e-8,
    )


def test_observation_influence_decreases_with_distance():
    """The Gaussian covariance should reduce distant corrections."""

    background = np.zeros((7, 7))

    observations = np.array([1.0])

    locations = np.array([
        [3.0, 3.0],
    ])

    config = OIConfig(
        background_error_std=1.0,
        observation_error_std=0.1,
        correlation_length=1.0,
    )

    analysis = optimal_interpolation(
        background,
        observations,
        locations,
        config=config,
    )

    centre_correction = abs(analysis[3, 3])
    nearby_correction = abs(analysis[3, 4])
    distant_correction = abs(analysis[3, 6])

    assert centre_correction > nearby_correction
    assert nearby_correction > distant_correction


def test_lower_observation_error_produces_stronger_update():
    """More reliable observations should receive greater weight."""

    background = np.zeros((5, 5))

    observations = np.array([1.0])

    locations = np.array([
        [2.0, 2.0],
    ])

    accurate_config = OIConfig(
        background_error_std=1.0,
        observation_error_std=0.1,
    )

    uncertain_config = OIConfig(
        background_error_std=1.0,
        observation_error_std=2.0,
    )

    accurate_analysis = optimal_interpolation(
        background,
        observations,
        locations,
        config=accurate_config,
    )

    uncertain_analysis = optimal_interpolation(
        background,
        observations,
        locations,
        config=uncertain_config,
    )

    assert accurate_analysis[2, 2] > uncertain_analysis[2, 2]


def test_assimilate_multiple_state_variables():
    """OI should independently assimilate common state variables."""

    background_state = {
        "u": np.zeros((5, 5)),
        "v": np.zeros((5, 5)),
        "h": np.full((5, 5), 100.0),
    }

    observations = {
        "u": np.array([2.0]),
        "v": np.array([-1.0]),
        "h": np.array([101.0]),
    }

    locations = np.array([
        [2.0, 2.0],
    ])

    analysis = assimilate_state(
        background_state,
        observations,
        locations,
    )

    assert set(analysis.keys()) == {"u", "v", "h"}

    assert analysis["u"][2, 2] > 0.0
    assert analysis["v"][2, 2] < 0.0
    assert analysis["h"][2, 2] > 100.0


def test_unobserved_variables_are_not_modified():
    """Variables without observations should not be assimilated."""

    background_state = {
        "u": np.zeros((5, 5)),
        "v": np.ones((5, 5)),
    }

    observations = {
        "u": np.array([1.0]),
    }

    locations = np.array([
        [2.0, 2.0],
    ])

    analysis = assimilate_state(
        background_state,
        observations,
        locations,
    )

    assert "u" in analysis
    assert "v" not in analysis


def test_observation_residual():
    """Residual should equal observation minus sampled model value."""

    field = np.full((5, 5), 10.0)

    observations = np.array([
        12.0,
        8.0,
    ])

    locations = np.array([
        [1.0, 1.0],
        [3.0, 3.0],
    ])

    residual = observation_residual(
        field,
        observations,
        locations,
    )

    np.testing.assert_allclose(
        residual,
        np.array([2.0, -2.0]),
    )


def test_invalid_observation_location_is_rejected():
    """Coordinates outside the model domain must raise an error."""

    background = np.zeros((5, 5))

    observations = np.array([1.0])

    locations = np.array([
        [10.0, 2.0],
    ])

    with pytest.raises(ValueError):
        optimal_interpolation(
            background,
            observations,
            locations,
        )


def test_non_finite_observations_are_rejected():
    """NaN observations must not enter the analysis."""

    background = np.zeros((5, 5))

    observations = np.array([np.nan])

    locations = np.array([
        [2.0, 2.0],
    ])

    with pytest.raises(ValueError):
        optimal_interpolation(
            background,
            observations,
            locations,
        )


def test_empty_observations_are_rejected():
    """An analysis cannot be performed without observations."""

    background = np.zeros((5, 5))

    observations = np.array([])

    locations = np.empty((0, 2))

    with pytest.raises(ValueError):
        optimal_interpolation(
            background,
            observations,
            locations,
        )