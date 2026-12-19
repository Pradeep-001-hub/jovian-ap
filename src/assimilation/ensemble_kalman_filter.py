"""
Ensemble Transform Kalman Filter (ETKF)
=======================================

JOVIAN-AP

A deterministic ensemble-based data assimilation module.

The implementation uses an ensemble-space formulation.
It is independent of the OpenFOAM solver and can be tested
using idealised atmospheric states before integration.

State convention
----------------
ensemble.shape = (ensemble_size, state_dimension)

Each row represents one complete model state.

Observation convention
----------------------
observations.shape = (observation_dimension,)

observation_operator.shape =
(observation_dimension, state_dimension)

The observation operator is assumed to be linear.
"""

from dataclasses import dataclass

import numpy as np


@dataclass
class ETKFConfig:
    """Configuration parameters for the ETKF."""

    observation_error_std: float = 1.0
    minimum_ensemble_size: int = 3
    eigenvalue_tolerance: float = 1e-12


def _validate_inputs(ensemble, observations, H, config):
    """Validate dimensions and numerical values."""

    ensemble = np.asarray(ensemble, dtype=float)
    observations = np.asarray(observations, dtype=float)
    H = np.asarray(H, dtype=float)

    if ensemble.ndim != 2:
        raise ValueError("Ensemble must be a two-dimensional array.")

    if observations.ndim != 1:
        raise ValueError("Observations must be a one-dimensional array.")

    if H.ndim != 2:
        raise ValueError("Observation operator must be two-dimensional.")

    ensemble_size, state_dimension = ensemble.shape
    observation_dimension = observations.size

    if ensemble_size < config.minimum_ensemble_size:
        raise ValueError("Ensemble size is too small.")

    if H.shape != (observation_dimension, state_dimension):
        raise ValueError("Observation operator has an incompatible shape.")

    if observation_dimension == 0:
        raise ValueError("At least one observation is required.")

    if not np.all(np.isfinite(ensemble)):
        raise ValueError("Ensemble contains non-finite values.")

    if not np.all(np.isfinite(observations)):
        raise ValueError("Observations contain non-finite values.")

    if not np.all(np.isfinite(H)):
        raise ValueError("Observation operator contains non-finite values.")

    if config.observation_error_std <= 0:
        raise ValueError("Observation error standard deviation must be positive.")

    if config.eigenvalue_tolerance <= 0:
        raise ValueError("Eigenvalue tolerance must be positive.")

    return ensemble, observations, H


def ensemble_statistics(ensemble):
    """
    Calculate ensemble mean and perturbations.

    Returns
    -------
    mean : ndarray
        Ensemble mean state.

    perturbations : ndarray
        Mean-centred ensemble perturbations.
    """

    ensemble = np.asarray(ensemble, dtype=float)

    if ensemble.ndim != 2:
        raise ValueError("Ensemble must be two-dimensional.")

    mean = np.mean(ensemble, axis=0)

    perturbations = ensemble - mean

    return mean, perturbations


def ensemble_covariance(perturbations):
    """
    Calculate the sample covariance matrix.

    The ensemble is arranged as:
        (ensemble_size, state_dimension)
    """

    perturbations = np.asarray(perturbations, dtype=float)

    if perturbations.ndim != 2:
        raise ValueError("Perturbations must be two-dimensional.")

    ensemble_size = perturbations.shape[0]

    if ensemble_size < 2:
        raise ValueError("At least two ensemble members are required.")

    covariance = (
        perturbations.T @ perturbations
    ) / (ensemble_size - 1)

    return covariance


def etkf_analysis(ensemble, observations, H, config=None):
    """
    Perform one deterministic ETKF analysis update.

    Parameters
    ----------
    ensemble : ndarray
        Forecast ensemble with shape (N, M).

    observations : ndarray
        Observation vector with shape (P,).

    H : ndarray
        Linear observation operator with shape (P, M).

    config : ETKFConfig, optional
        Filter configuration.

    Returns
    -------
    analysis_ensemble : ndarray
        Updated ensemble with shape (N, M).

    diagnostics : dict
        Analysis information for verification.
    """

    if config is None:
        config = ETKFConfig()

    ensemble, observations, H = _validate_inputs(
        ensemble,
        observations,
        H,
        config,
    )

    ensemble_size, state_dimension = ensemble.shape

    # --------------------------------------------------
    # 1. Forecast ensemble statistics
    # --------------------------------------------------

    forecast_mean, perturbations = ensemble_statistics(
        ensemble
    )

    # --------------------------------------------------
    # 2. Map the ensemble into observation space
    # --------------------------------------------------

    forecast_observations = ensemble @ H.T

    observation_mean = np.mean(
        forecast_observations,
        axis=0,
    )

    observation_perturbations = (
        forecast_observations - observation_mean
    )

    innovation = observations - observation_mean

    # --------------------------------------------------
    # 3. Construct ensemble-space anomalies
    # --------------------------------------------------

    A = perturbations.T / np.sqrt(ensemble_size - 1)

    Y = H @ A

    # --------------------------------------------------
    # 4. Construct the ETKF ensemble-space matrix
    # --------------------------------------------------

    observation_variance = (
        config.observation_error_std ** 2
    )

    C = (
        np.eye(ensemble_size)
        + (Y.T @ Y) / observation_variance
    )

    # Ensure numerical symmetry.
    C = 0.5 * (C + C.T)

    # --------------------------------------------------
    # 5. Calculate the ensemble-space mean weights
    # --------------------------------------------------

    right_hand_side = (
        Y.T @ innovation
    ) / observation_variance

    weights = np.linalg.solve(
        C,
        right_hand_side,
    )

    analysis_mean = (
        forecast_mean + A @ weights
    )

    # --------------------------------------------------
    # 6. Calculate the symmetric ensemble transform
    # --------------------------------------------------

    eigenvalues, eigenvectors = np.linalg.eigh(C)

    if np.any(eigenvalues <= config.eigenvalue_tolerance):
        raise ValueError(
            "ETKF matrix is not sufficiently positive definite."
        )

    inverse_sqrt_eigenvalues = 1.0 / np.sqrt(
        eigenvalues
    )

    transform = (
        eigenvectors
        @ np.diag(inverse_sqrt_eigenvalues)
        @ eigenvectors.T
    )

    # --------------------------------------------------
    # 7. Transform forecast perturbations
    # --------------------------------------------------

    analysis_anomalies = A @ transform

    analysis_ensemble = (
        analysis_mean
        + np.sqrt(ensemble_size - 1)
        * analysis_anomalies.T
    )

    # --------------------------------------------------
    # 8. Diagnostics
    # --------------------------------------------------

    analysis_mean_check = np.mean(
        analysis_ensemble,
        axis=0,
    )

    diagnostics = {
        "forecast_mean": forecast_mean,
        "analysis_mean": analysis_mean,
        "innovation": innovation,
        "forecast_observations": forecast_observations,
        "observation_mean": observation_mean,
        "ensemble_weights": weights,
        "transform_matrix": transform,
        "forecast_covariance": ensemble_covariance(
            perturbations
        ),
        "analysis_mean_error": np.linalg.norm(
            analysis_mean_check - analysis_mean
        ),
    }

    return analysis_ensemble, diagnostics