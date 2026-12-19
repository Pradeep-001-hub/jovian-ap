"""
Optimal Interpolation (OI) for JOVIAN-AP.

This module implements a deterministic, grid-based Optimal Interpolation
analysis step for the idealised Jovian rotating-flow model.

JOVIAN-AP uses OI to combine:

    background state
        +
    observational information
        ->
    analysed state

The implementation is intentionally written as a transparent research
prototype rather than as a black-box data-assimilation library.

Mathematical formulation
------------------------

Let x_b be the background state and y the observation vector.

The innovation is

    d = y - H(x_b)

where H is the observation operator.

The OI analysis is

    x_a = x_b + K d

with the gain

    K = B H^T (H B H^T + R)^(-1)

where:

    B = background-error covariance
    R = observation-error covariance

For the first JOVIAN-AP implementation, observations are represented
directly on model grid locations. Therefore the observation operator can
be represented by a sampling operation rather than by explicitly building
a very large matrix H.

The implementation supports scalar fields such as:

    u
    v
    h

and can also operate on a complete state dictionary.

Important scientific limitation
--------------------------------

This implementation uses an isotropic covariance model based on spatial
distance. It is therefore a controlled OI research baseline, not a claim
that Jovian atmospheric error covariance is isotropic.

The covariance model is:

    B_ij = sigma_b^2 exp[-r_ij^2 / (2 L_b^2)]

where:

    sigma_b = background-error standard deviation
    L_b     = background correlation length
    r_ij    = distance between grid point i and observation j

Observation errors are represented by

    R = sigma_o^2 I

for independent observations.

This baseline is intentionally simple so that later experiments can
investigate the effect of observation density, observation noise and
correlation length separately.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np


@dataclass(frozen=True)
class OIConfig:
    """
    Configuration for the Optimal Interpolation analysis.

    Parameters
    ----------
    background_error_std:
        Standard deviation of the assumed background error.

    observation_error_std:
        Standard deviation of the observation error.

    correlation_length:
        Spatial correlation length of the background-error covariance.

    minimum_depth:
        Minimum physically acceptable shallow-water depth.

    regularization:
        Small positive value added to the innovation covariance matrix
        before solving the linear system. This improves numerical
        conditioning without changing the intended OI formulation
        appreciably.
    """

    background_error_std: float = 1.0
    observation_error_std: float = 0.1
    correlation_length: float = 1.0
    minimum_depth: float = 1.0e-8
    regularization: float = 1.0e-10

    def __post_init__(self) -> None:
        if self.background_error_std <= 0.0:
            raise ValueError(
                "background_error_std must be positive."
            )

        if self.observation_error_std <= 0.0:
            raise ValueError(
                "observation_error_std must be positive."
            )

        if self.correlation_length <= 0.0:
            raise ValueError(
                "correlation_length must be positive."
            )

        if self.minimum_depth <= 0.0:
            raise ValueError(
                "minimum_depth must be positive."
            )

        if self.regularization < 0.0:
            raise ValueError(
                "regularization cannot be negative."
            )


def _validate_2d_field(
    field: np.ndarray,
    name: str,
) -> np.ndarray:
    """
    Validate and return a two-dimensional floating-point field.
    """

    array = np.asarray(field, dtype=float)

    if array.ndim != 2:
        raise ValueError(
            f"{name} must be a two-dimensional array; "
            f"received shape {array.shape}."
        )

    if not np.all(np.isfinite(array)):
        raise ValueError(
            f"{name} contains non-finite values."
        )

    return array


def _validate_observation_locations(
    observation_locations: np.ndarray,
    n_observations: int,
) -> np.ndarray:
    """
    Validate observation coordinates.

    Parameters
    ----------
    observation_locations:
        Array with shape (N, 2), where each row is (y, x).

    n_observations:
        Number of observations.

    Returns
    -------
    np.ndarray
        Floating-point coordinate array with shape (N, 2).
    """

    locations = np.asarray(
        observation_locations,
        dtype=float,
    )

    if locations.ndim != 2 or locations.shape[1] != 2:
        raise ValueError(
            "observation_locations must have shape (N, 2), "
            "with coordinates stored as (y, x)."
        )

    if locations.shape[0] != n_observations:
        raise ValueError(
            "Number of observation locations does not match "
            "number of observations."
        )

    if not np.all(np.isfinite(locations)):
        raise ValueError(
            "observation_locations contains non-finite values."
        )

    return locations


def _grid_coordinates(
    shape: tuple[int, int],
) -> np.ndarray:
    """
    Construct model-grid coordinates.

    The returned coordinates use the same convention as JOVIAN-AP
    observation locations:

        coordinate = (y, x)

    Returns
    -------
    np.ndarray
        Array with shape (ny * nx, 2).
    """

    ny, nx = shape

    y, x = np.meshgrid(
        np.arange(ny, dtype=float),
        np.arange(nx, dtype=float),
        indexing="ij",
    )

    return np.column_stack(
        (
            y.ravel(),
            x.ravel(),
        )
    )


def _nearest_grid_indices(
    observation_locations: np.ndarray,
    shape: tuple[int, int],
) -> np.ndarray:
    """
    Map continuous observation coordinates to nearest model-grid cells.
    """

    ny, nx = shape

    y = np.rint(observation_locations[:, 0]).astype(int)
    x = np.rint(observation_locations[:, 1]).astype(int)

    if np.any(y < 0) or np.any(y >= ny):
        raise ValueError(
            "At least one observation has an invalid y-coordinate."
        )

    if np.any(x < 0) or np.any(x >= nx):
        raise ValueError(
            "At least one observation has an invalid x-coordinate."
        )

    return y * nx + x


def _background_covariance(
    grid_coordinates: np.ndarray,
    observation_locations: np.ndarray,
    config: OIConfig,
) -> np.ndarray:
    """
    Construct the background-to-observation covariance matrix.

    This is the matrix corresponding to

        B H^T

    for the nearest-grid-point observation operator.

    Each element is

        Cov(x_i, y_j)
        =
        sigma_b^2
        exp[-r_ij^2 / (2 L_b^2)].
    """

    differences = (
        grid_coordinates[:, None, :]
        - observation_locations[None, :, :]
    )

    squared_distance = np.sum(
        differences**2,
        axis=2,
    )

    return (
        config.background_error_std**2
        * np.exp(
            -squared_distance
            / (
                2.0 * config.correlation_length**2
            )
        )
    )


def _observation_covariance(
    observation_locations: np.ndarray,
    config: OIConfig,
) -> np.ndarray:
    """
    Construct the observation-space covariance matrix.

    For the baseline JOVIAN-AP implementation, observation errors are
    assumed independent:

        R = sigma_o^2 I
    """

    n_observations = observation_locations.shape[0]

    return (
        config.observation_error_std**2
        * np.eye(n_observations)
    )


def optimal_interpolation(
    background: np.ndarray,
    observations: np.ndarray,
    observation_locations: np.ndarray,
    *,
    config: Optional[OIConfig] = None,
) -> np.ndarray:
    """
    Perform Optimal Interpolation on a single scalar field.

    Parameters
    ----------
    background:
        Background model field with shape (ny, nx).

    observations:
        Observation values with shape (N,).

    observation_locations:
        Observation coordinates with shape (N, 2), using (y, x).

    config:
        Optional OIConfig instance.

    Returns
    -------
    np.ndarray
        Analysed field with the same shape as `background`.

    Notes
    -----
    The analysis equation is

        x_a = x_b + K (y - H x_b)

    with

        K = B H^T (H B H^T + R)^(-1).

    The implementation avoids explicitly constructing H because the
    observation operator is nearest-grid sampling.
    """

    if config is None:
        config = OIConfig()

    background = _validate_2d_field(
        background,
        "background",
    )

    observations = np.asarray(
        observations,
        dtype=float,
    )

    if observations.ndim != 1:
        raise ValueError(
            "observations must be a one-dimensional array."
        )

    if not np.all(np.isfinite(observations)):
        raise ValueError(
            "observations contains non-finite values."
        )

    locations = _validate_observation_locations(
        observation_locations,
        observations.size,
    )

    if observations.size == 0:
        raise ValueError(
            "At least one observation is required."
        )

    grid_coordinates = _grid_coordinates(
        background.shape,
    )

    observation_indices = _nearest_grid_indices(
        locations,
        background.shape,
    )

    background_vector = background.ravel()

    sampled_background = background_vector[
        observation_indices
    ]

    innovation = (
        observations
        - sampled_background
    )

    effective_observation_locations = grid_coordinates[
    observation_indices
]

background_observation_covariance = _background_covariance(
    grid_coordinates,
    effective_observation_locations,
    config,
)
    )

    observation_covariance = _observation_covariance(
        locations,
        config,
    )

    innovation_covariance = (
        background_observation_covariance[
            observation_indices,
            :
        ]
        + observation_covariance
    )

    if config.regularization > 0.0:
        innovation_covariance = (
            innovation_covariance
            + config.regularization
            * np.eye(observations.size)
        )

    gain_innovation = np.linalg.solve(
        innovation_covariance,
        innovation,
    )

    analysis_vector = (
        background_vector
        + background_observation_covariance
        @ gain_innovation
    )

    analysis = analysis_vector.reshape(
        background.shape
    )

    return analysis


def assimilate_state(
    background_state: dict[str, np.ndarray],
    observations: dict[str, np.ndarray],
    observation_locations: np.ndarray,
    *,
    config: Optional[OIConfig] = None,
) -> dict[str, np.ndarray]:
    """
    Apply OI independently to multiple scalar state variables.

    Parameters
    ----------
    background_state:
        Dictionary of model fields, for example:

            {
                "u": u_background,
                "v": v_background,
                "h": h_background,
            }

    observations:
        Dictionary containing observations for the same variables.

    observation_locations:
        Shared observation coordinates with shape (N, 2).

    config:
        Optional OIConfig instance.

    Returns
    -------
    dict[str, np.ndarray]
        Analysed state.

    Notes
    -----
    Only variables present in both dictionaries are assimilated.

    This explicit behaviour prevents accidental assimilation of a state
    variable for which no observations exist.
    """

    if not isinstance(background_state, dict):
        raise TypeError(
            "background_state must be a dictionary."
        )

    if not isinstance(observations, dict):
        raise TypeError(
            "observations must be a dictionary."
        )

    common_variables = sorted(
        set(background_state).intersection(
            observations
        )
    )

    if not common_variables:
        raise ValueError(
            "No common state variables were found between "
            "background_state and observations."
        )

    analysis_state = {}

    for variable in common_variables:
        analysis_state[variable] = optimal_interpolation(
            background_state[variable],
            observations[variable],
            observation_locations,
            config=config,
        )

    return analysis_state


def observation_residual(
    field: np.ndarray,
    observations: np.ndarray,
    observation_locations: np.ndarray,
) -> np.ndarray:
    """
    Compute observation-minus-model residuals.

    This is useful for evaluating the analysis independently of the
    assimilation algorithm.

        residual = y - H(x)

    Parameters
    ----------
    field:
        Model field with shape (ny, nx).

    observations:
        Observation values with shape (N,).

    observation_locations:
        Observation coordinates with shape (N, 2).

    Returns
    -------
    np.ndarray
        Innovation/residual vector.
    """

    field = _validate_2d_field(
        field,
        "field",
    )

    observations = np.asarray(
        observations,
        dtype=float,
    )

    if observations.ndim != 1:
        raise ValueError(
            "observations must be one-dimensional."
        )

    locations = _validate_observation_locations(
        observation_locations,
        observations.size,
    )

    indices = _nearest_grid_indices(
        locations,
        field.shape,
    )

    sampled_field = field.ravel()[indices]

    return observations - sampled_field