"""
Mathematical Verification Tests for the Controlled ETKF Experiment
==================================================================

JOVIAN-AP

These tests compare the ETKF implementation against
analytical results calculated independently.

The experiment uses five ensemble members and three
state variables: u, v and h.

The observation measures only u.
"""

import numpy as np

from src.assimilation.ensemble_kalman_filter import (
    ETKFConfig,
    etkf_analysis,
    ensemble_statistics,
    ensemble_covariance,
)


def create_experiment():

    ensemble = np.array([
        [8.0, 2.0, 5.0],
        [9.0, 3.0, 4.0],
        [10.0, 4.0, 6.0],
        [11.0, 5.0, 5.0],
        [12.0, 6.0, 7.0],
    ])

    observations = np.array([10.5])

    observation_operator = np.array([
        [1.0, 0.0, 0.0]
    ])

    config = ETKFConfig(
        observation_error_std=0.5
    )

    return ensemble, observations, observation_operator, config


def test_forecast_mean_matches_analytical_result():

    ensemble, _, _, _ = create_experiment()

    forecast_mean, _ = ensemble_statistics(ensemble)

    expected = np.array([10.0, 4.0, 5.4])

    np.testing.assert_allclose(
        forecast_mean,
        expected,
        rtol=1e-10,
        atol=1e-10,
    )


def test_forecast_covariance_matches_analytical_result():

    ensemble, _, _, _ = create_experiment()

    _, perturbations = ensemble_statistics(ensemble)

    covariance = ensemble_covariance(perturbations)

    expected = np.array([
        [2.5, 2.5, 1.0],
        [2.5, 2.5, 1.0],
        [1.0, 1.0, 1.3],
    ])

    np.testing.assert_allclose(
        covariance,
        expected,
        rtol=1e-10,
        atol=1e-10,
    )


def test_etkf_analysis_mean_matches_analytical_result():

    ensemble, observations, H, config = create_experiment()

    analysis_ensemble, _ = etkf_analysis(
        ensemble,
        observations,
        H,
        config,
    )

    analysis_mean, _ = ensemble_statistics(analysis_ensemble)

    expected = np.array([
        10.4545454545,
        4.4545454545,
        5.5818181818,
    ])

    np.testing.assert_allclose(
        analysis_mean,
        expected,
        rtol=1e-8,
        atol=1e-8,
    )


def test_etkf_analysis_covariance_matches_analytical_result():

    ensemble, observations, H, config = create_experiment()

    analysis_ensemble, _ = etkf_analysis(
        ensemble,
        observations,
        H,
        config,
    )

    _, analysis_perturbations = ensemble_statistics(
        analysis_ensemble
    )

    analysis_covariance = ensemble_covariance(
        analysis_perturbations
    )

    expected = np.array([
        [0.2272727273, 0.2272727273, 0.0909090909],
        [0.2272727273, 0.2272727273, 0.0909090909],
        [0.0909090909, 0.0909090909, 0.9363636364],
    ])

    np.testing.assert_allclose(
        analysis_covariance,
        expected,
        rtol=1e-8,
        atol=1e-8,
    )


def test_analysis_ensemble_mean_is_consistent():

    ensemble, observations, H, config = create_experiment()

    analysis_ensemble, diagnostics = etkf_analysis(
        ensemble,
        observations,
        H,
        config,
    )

    calculated_mean, _ = ensemble_statistics(
        analysis_ensemble
    )

    np.testing.assert_allclose(
        calculated_mean,
        diagnostics["analysis_mean"],
        rtol=1e-10,
        atol=1e-10,
    )


def test_assimilation_reduces_uncertainty():

    ensemble, observations, H, config = create_experiment()

    _, forecast_perturbations = ensemble_statistics(ensemble)

    forecast_covariance = ensemble_covariance(
        forecast_perturbations
    )

    analysis_ensemble, _ = etkf_analysis(
        ensemble,
        observations,
        H,
        config,
    )

    _, analysis_perturbations = ensemble_statistics(
        analysis_ensemble
    )

    analysis_covariance = ensemble_covariance(
        analysis_perturbations
    )

    assert analysis_covariance[0, 0] < forecast_covariance[0, 0]

    assert analysis_covariance[1, 1] < forecast_covariance[1, 1]

    assert analysis_covariance[2, 2] < forecast_covariance[2, 2]


def test_unobserved_variables_receive_cross_covariance_updates():

    ensemble, observations, H, config = create_experiment()

    forecast_mean, _ = ensemble_statistics(ensemble)

    analysis_ensemble, _ = etkf_analysis(
        ensemble,
        observations,
        H,
        config,
    )

    analysis_mean, _ = ensemble_statistics(analysis_ensemble)

    # The observation directly measures only u.
    # However, ensemble cross-covariance allows v and h
    # to receive analysis corrections.

    assert analysis_mean[1] != forecast_mean[1]

    assert analysis_mean[2] != forecast_mean[2]