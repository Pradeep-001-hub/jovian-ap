import numpy as np
import pytest

from src.assimilation.ensemble_kalman_filter import (
    ETKFConfig,
    ensemble_statistics,
    ensemble_covariance,
    etkf_analysis,
)


def create_test_ensemble():
    """Create a reproducible ensemble for testing."""

    return np.array([
        [8.0, 2.0, 5.0],
        [9.0, 3.0, 4.0],
        [10.0, 4.0, 6.0],
        [11.0, 5.0, 5.0],
        [12.0, 6.0, 7.0],
    ])


def test_ensemble_statistics():
    ensemble = create_test_ensemble()

    mean, perturbations = ensemble_statistics(ensemble)

    assert mean.shape == (3,)
    assert perturbations.shape == ensemble.shape

    np.testing.assert_allclose(
        np.mean(perturbations, axis=0),
        np.zeros(3),
        atol=1e-12,
    )


def test_ensemble_covariance_shape():
    ensemble = create_test_ensemble()

    _, perturbations = ensemble_statistics(ensemble)

    covariance = ensemble_covariance(perturbations)

    assert covariance.shape == (3, 3)


def test_covariance_is_symmetric():
    ensemble = create_test_ensemble()

    _, perturbations = ensemble_statistics(ensemble)

    covariance = ensemble_covariance(perturbations)

    np.testing.assert_allclose(
        covariance,
        covariance.T,
        atol=1e-12,
    )


def test_covariance_is_positive_semidefinite():
    ensemble = create_test_ensemble()

    _, perturbations = ensemble_statistics(ensemble)

    covariance = ensemble_covariance(perturbations)

    eigenvalues = np.linalg.eigvalsh(covariance)

    assert np.all(eigenvalues >= -1e-12)


def test_etkf_preserves_ensemble_shape():
    ensemble = create_test_ensemble()

    observations = np.array([10.5])

    H = np.array([
        [1.0, 0.0, 0.0],
    ])

    analysis, diagnostics = etkf_analysis(
        ensemble,
        observations,
        H,
    )

    assert analysis.shape == ensemble.shape
    assert "forecast_mean" in diagnostics
    assert "analysis_mean" in diagnostics
    assert "innovation" in diagnostics


def test_analysis_moves_towards_observation():
    ensemble = create_test_ensemble()

    observations = np.array([20.0])

    H = np.array([
        [1.0, 0.0, 0.0],
    ])

    analysis, diagnostics = etkf_analysis(
        ensemble,
        observations,
        H,
    )

    forecast_error = abs(
        diagnostics["forecast_mean"][0] - observations[0]
    )

    analysis_error = abs(
        diagnostics["analysis_mean"][0] - observations[0]
    )

    assert analysis_error < forecast_error


def test_analysis_reduces_ensemble_spread():
    ensemble = create_test_ensemble()

    observations = np.array([10.5])

    H = np.array([
        [1.0, 0.0, 0.0],
    ])

    analysis, _ = etkf_analysis(
        ensemble,
        observations,
        H,
    )

    forecast_spread = np.var(ensemble, axis=0)

    analysis_spread = np.var(analysis, axis=0)

    assert analysis_spread[0] < forecast_spread[0]


def test_analysis_ensemble_is_mean_centered():
    ensemble = create_test_ensemble()

    observations = np.array([10.5])

    H = np.array([
        [1.0, 0.0, 0.0],
    ])

    analysis, diagnostics = etkf_analysis(
        ensemble,
        observations,
        H,
    )

    np.testing.assert_allclose(
        np.mean(analysis, axis=0),
        diagnostics["analysis_mean"],
        atol=1e-10,
    )


def test_invalid_ensemble_dimension_is_rejected():
    ensemble = np.array([1.0, 2.0, 3.0])

    observations = np.array([2.0])

    H = np.array([[1.0, 0.0, 0.0]])

    with pytest.raises(ValueError):
        etkf_analysis(ensemble, observations, H)


def test_incompatible_observation_operator_is_rejected():
    ensemble = create_test_ensemble()

    observations = np.array([2.0])

    H = np.array([
        [1.0, 0.0],
    ])

    with pytest.raises(ValueError):
        etkf_analysis(ensemble, observations, H)


def test_nonfinite_observation_is_rejected():
    ensemble = create_test_ensemble()

    observations = np.array([np.nan])

    H = np.array([
        [1.0, 0.0, 0.0],
    ])

    with pytest.raises(ValueError):
        etkf_analysis(ensemble, observations, H)


def test_empty_observation_vector_is_rejected():
    ensemble = create_test_ensemble()

    observations = np.array([])

    H = np.empty((0, 3))

    with pytest.raises(ValueError):
        etkf_analysis(ensemble, observations, H)


def test_zero_observation_error_is_rejected():
    ensemble = create_test_ensemble()

    observations = np.array([10.0])

    H = np.array([
        [1.0, 0.0, 0.0],
    ])

    config = ETKFConfig(
        observation_error_std=0.0
    )

    with pytest.raises(ValueError):
        etkf_analysis(
            ensemble,
            observations,
            H,
            config,
        )