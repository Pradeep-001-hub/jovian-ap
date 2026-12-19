"""
Controlled Linear ETKF Experiment
=================================

JOVIAN-AP

Purpose
-------
Demonstrate how one observation modifies an ensemble
through the Ensemble Transform Kalman Filter.

This is a controlled mathematical experiment.

It is not yet a simulation of Jupiter's atmosphere.
"""

import numpy as np

from src.assimilation.ensemble_kalman_filter import (
    ETKFConfig,
    etkf_analysis,
    ensemble_statistics,
    ensemble_covariance,
)


def run_experiment():

    # --------------------------------------------------
    # 1. Define the forecast ensemble
    # --------------------------------------------------

    ensemble = np.array([
        [8.0, 2.0, 5.0],
        [9.0, 3.0, 4.0],
        [10.0, 4.0, 6.0],
        [11.0, 5.0, 5.0],
        [12.0, 6.0, 7.0],
    ])

    # State variables:
    # Column 1: zonal velocity (u)
    # Column 2: meridional velocity (v)
    # Column 3: layer thickness (h)

    # --------------------------------------------------
    # 2. Define one observation
    # --------------------------------------------------

    observations = np.array([10.5])

    # Observe only the zonal velocity.
    H = np.array([
        [1.0, 0.0, 0.0]
    ])

    # --------------------------------------------------
    # 3. Configure observation uncertainty
    # --------------------------------------------------

    config = ETKFConfig(
        observation_error_std=0.5
    )

    # --------------------------------------------------
    # 4. Calculate forecast statistics
    # --------------------------------------------------

    forecast_mean, forecast_perturbations = (
        ensemble_statistics(ensemble)
    )

    forecast_covariance = ensemble_covariance(
        forecast_perturbations
    )

    # --------------------------------------------------
    # 5. Perform ETKF analysis
    # --------------------------------------------------

    analysis_ensemble, diagnostics = etkf_analysis(
        ensemble,
        observations,
        H,
        config,
    )

    # --------------------------------------------------
    # 6. Calculate analysis statistics
    # --------------------------------------------------

    analysis_mean, analysis_perturbations = (
        ensemble_statistics(analysis_ensemble)
    )

    analysis_covariance = ensemble_covariance(
        analysis_perturbations
    )

    # --------------------------------------------------
    # 7. Display results
    # --------------------------------------------------

    np.set_printoptions(
        precision=5,
        suppress=True,
    )

    print("\nJOVIAN-AP: CONTROLLED ETKF EXPERIMENT")

    print("\nForecast ensemble:")
    print(ensemble)

    print("\nObservation:")
    print(observations)

    print("\nForecast mean:")
    print(forecast_mean)

    print("\nAnalysis mean:")
    print(analysis_mean)

    print("\nForecast covariance:")
    print(forecast_covariance)

    print("\nAnalysis covariance:")
    print(analysis_covariance)

    print("\nInnovation:")
    print(diagnostics["innovation"])

    print("\nAnalysis ensemble:")
    print(analysis_ensemble)

    print("\nAnalysis mean consistency error:")
    print(diagnostics["analysis_mean_error"])

    return {
        "forecast_ensemble": ensemble,
        "analysis_ensemble": analysis_ensemble,
        "forecast_mean": forecast_mean,
        "analysis_mean": analysis_mean,
        "forecast_covariance": forecast_covariance,
        "analysis_covariance": analysis_covariance,
        "diagnostics": diagnostics,
    }


if __name__ == "__main__":
    run_experiment()