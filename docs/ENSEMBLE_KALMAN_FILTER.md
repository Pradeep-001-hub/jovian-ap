JOVIAN-AP

ENSEMBLE KALMAN FILTER (EnKF)

Theoretical Foundation, Mathematical Formulation and Research Methodology

Project: Jovian Atmospheric Observation, Reconstruction and Prediction System

Research Area: Computational Fluid Dynamics, Geophysical Fluid Dynamics and Data Assimilation

Primary Application: Reconstruction and prediction of idealised Jovian zonal jets and atmospheric vortices

Primary Method: Ensemble Kalman Filter (EnKF)

Planned Formulation: Ensemble Transform Kalman Filter (ETKF)

Document Status: Theoretical and methodological foundation

---

1. INTRODUCTION

JOVIAN-AP is a computational research project designed to investigate how incomplete atmospheric observations can be combined with numerical modelling to reconstruct and predict idealised atmospheric structures on Jupiter.

Jupiter possesses a complex atmospheric circulation characterised by alternating zonal bands, powerful east-west atmospheric currents and large-scale vortices.

Numerical models can reproduce selected aspects of these atmospheric phenomena. However, their predictions are affected by uncertainty in initial conditions, numerical approximations, physical assumptions and incomplete observational information.

Observations can help reduce these uncertainties. However, measurements are generally available only at selected locations and times.

This creates an important scientific problem:

How can we reconstruct a spatially distributed atmospheric state using a numerical model and only a limited number of observations?

JOVIAN-AP investigates this problem through data assimilation.

The project will investigate the Ensemble Kalman Filter, which uses multiple model simulations to estimate forecast uncertainty and determine how observations should modify the predicted atmospheric state.

The central research question is:

«How do planetary rotation, sparse observation coverage, ensemble uncertainty and data assimilation influence the reconstruction and prediction of idealised Jovian zonal jets and vortices?»

---

2. UNDERSTANDING JOVIAN ATMOSPHERIC STRUCTURES

2.1 What Are Zonal Jets?

A zonal jet is a relatively narrow, strong atmospheric current flowing predominantly in the east-west direction.

The term zonal refers to the east-west direction on a rotating planet.

Jupiter displays prominent alternating atmospheric bands associated with strong zonal circulation.

In a mathematical model, zonal velocity is represented by:

u = u(x, y, t)

where:

- u = zonal velocity.
- x = east-west coordinate.
- y = north-south coordinate.
- t = time.

The velocity of a zonal jet varies with latitude.

For example, an idealised velocity distribution may contain a strong eastward current near its centre and weaker currents in neighbouring regions.

A simplified prescribed jet profile can be represented as:

u(y) = U_max * exp(-((y - y0)/L)^2)

where:

- U_max = maximum zonal velocity.
- y0 = jet-centre coordinate.
- L = characteristic jet width.
- exp = exponential function.

At the jet centre:

u(y0) = U_max

As the distance from the jet centre increases, the prescribed velocity decreases.

This provides a convenient initial atmospheric structure for controlled numerical experiments.

Scientific qualification: A prescribed Gaussian velocity profile is not automatically a dynamically balanced or steady solution of the governing shallow-water equations. Its physical consistency must be investigated through the numerical model.

2.2 Why Are Zonal Jets Important?

Zonal jets involve several interacting physical processes:

1. Planetary rotation.
2. Meridional velocity gradients.
3. Relative vorticity.
4. Potential vorticity.
5. Wave propagation.
6. Hydrodynamic instability.
7. Nonlinear interactions.
8. Energy transfer between spatial scales.

These processes make zonal jets useful structures for investigating rotating atmospheric flow and data assimilation.

For JOVIAN-AP, they provide an initial reference structure for testing whether sparse observations can reconstruct an atmospheric velocity field.

2.3 What Are Atmospheric Vortices?

A vortex is a rotating fluid structure.

Unlike a predominantly east-west zonal jet, a vortex contains spatially varying rotational motion.

For two-dimensional atmospheric flow, relative vorticity is defined as:

zeta = dv/dx - du/dy

where:

- zeta = relative vorticity.
- u = zonal velocity.
- v = meridional velocity.

Vortices are particularly interesting for data assimilation because their reconstruction requires information about both velocity components and their spatial relationships.

JOVIAN-AP will investigate idealised vortices as a second atmospheric reconstruction problem after establishing the zonal jet experiments.

---

3. WHAT IS DATA ASSIMILATION?

Data assimilation is the mathematical process of combining information from numerical models and observations to estimate the state of a physical system.

A numerical model provides a prediction of the atmospheric state.

An observation provides a measurement of the atmosphere.

Neither source is necessarily perfect.

Numerical model uncertainty may arise from:

- Imperfect initial conditions.
- Numerical discretisation.
- Simplified physical assumptions.
- Uncertain model parameters.
- Imperfect boundary conditions.
- Unresolved physical processes.

Observational uncertainty may arise from:

- Instrument limitations.
- Measurement noise.
- Incomplete spatial coverage.
- Temporal sampling limitations.
- Observation-processing errors.

Data assimilation combines these two sources of information.

The resulting estimate is called the analysis state.

3.1 Three Fundamental States

Background state:

The numerical model estimate before incorporating the new observations.

Observation state:

The information obtained from measurements.

Analysis state:

The updated atmospheric estimate after combining the background and observational information.

The general observation equation is:

y = H(x) + epsilon

For a linear observation operator:

y = Hx + epsilon

where:

- y = observation vector.
- x = complete model state.
- H = observation operator.
- epsilon = observation error.

The observation operator connects the complete numerical model state to the quantities that can actually be measured.

For example, a numerical atmospheric model may contain thousands of values for u, v and h, while the observations may measure only zonal velocity at ten selected locations.

The observation operator extracts the corresponding model values.

3.2 Innovation

Innovation measures the difference between observations and the corresponding background forecast.

d = y - Hx_b

where:

- d = innovation.
- y = observation vector.
- H = observation operator.
- x_b = background state.

For example:

Observed velocity = 112 m/s

Background velocity = 100 m/s

Therefore:

d = 112 - 100

d = 12 m/s

The innovation indicates disagreement between the forecast and observations.

However, the innovation alone does not determine how much correction should be applied. That depends on the uncertainty of the forecast and observations.

---

4. WHAT IS AN ENSEMBLE?

An ensemble is a collection of multiple plausible representations of the same physical system.

Instead of considering one atmospheric forecast as the only possible prediction, we consider several possible forecasts.

Each simulation is called an ensemble member.

Mathematically:

E = {x(1), x(2), ..., x(N)}

where:

- E = ensemble.
- N = number of ensemble members.
- x(i) = state of ensemble member i.

In JOVIAN-AP, every ensemble member represents a complete atmospheric state:

x(i) = [u(i), v(i), h(i)]

where:

- u(i) = zonal velocity field.
- v(i) = meridional velocity field.
- h(i) = fluid-layer thickness field.

These are spatial fields, not merely individual velocity numbers.

4.1 Why Do We Need Multiple Simulations?

Suppose the estimated maximum zonal jet velocity is:

U_max = 100 m/s

However, the exact initial velocity is uncertain.

Several plausible initial estimates may be:

96 m/s, 98 m/s, 101 m/s, 103 m/s and 105 m/s.

Instead of selecting only one value, we generate several atmospheric initial states.

Each initial state is advanced using the same governing numerical model.

The resulting simulations form an ensemble.

Example:

Member| Maximum jet velocity
1| 96 m/s
2| 98 m/s
3| 101 m/s
4| 103 m/s
5| 105 m/s

These numbers are illustrative, not actual Jovian measurements.

4.2 Ensemble Mean

The ensemble mean is the average of all ensemble members.

x_mean = (1/N) * sum(x(i))

For the five illustrative velocities:

U_mean = (96 + 98 + 101 + 103 + 105)/5

U_mean = 100.6 m/s

The ensemble mean provides a central estimate of the atmospheric state.

4.3 Ensemble Spread

Ensemble spread describes the variability among ensemble members.

For a scalar state variable, the ensemble variance is:

P = (1/(N-1)) * sum((x(i) - x_mean)^2)

The standard deviation is:

sigma = sqrt(P)

A small spread indicates that the ensemble members agree closely.

A large spread indicates greater disagreement and estimated uncertainty.

Ensemble spread is not automatically equal to actual forecast error. Its reliability must be evaluated against reference data.

4.4 Generating Ensemble Members

For JOVIAN-AP, ensemble members will initially be generated by introducing controlled perturbations into physically meaningful initial atmospheric fields.

For example:

u(i)(x,y) = u0(x,y) + delta_u(i)(x,y)

v(i)(x,y) = v0(x,y) + delta_v(i)(x,y)

h(i)(x,y) = h0(x,y) + delta_h(i)(x,y)

where:

- u0, v0 and h0 are reference initial fields.
- delta_u, delta_v and delta_h are perturbations.
- i identifies the ensemble member.

The perturbations must be designed carefully.

Independent random noise at every grid point may introduce unrealistic small-scale structures.

Therefore, ensemble generation must consider:

- Perturbation magnitude.
- Spatial correlation.
- Physical admissibility.
- Positive layer thickness.
- Dynamical balance where appropriate.

The initial ensemble-generation method will be documented and tested for sensitivity to perturbation amplitude and ensemble size.

---

5. WHAT IS THE ENSEMBLE KALMAN FILTER?

The Ensemble Kalman Filter is a sequential data-assimilation method that combines numerical forecasts with observations using uncertainty estimates obtained from an ensemble of model states.

The classical Kalman filter estimates the state of a system using its forecast and forecast-error covariance.

For large atmospheric systems, directly storing and manipulating the full covariance matrix can be computationally expensive.

EnKF approximates the forecast covariance using ensemble members.

Its central principle is:

Use the differences between ensemble members to estimate forecast uncertainty and determine how observations should modify the atmospheric state.

EnKF has two major stages:

1. Forecast step.
2. Analysis step.

These stages are repeated as new observations become available.

---

6. THE FORECAST STEP

Each ensemble member is advanced independently using the numerical atmospheric model.

The forecast equation is:

x_f(k,i) = M(x_a(k-1,i))

where:

- x_f(k,i) = forecast state of member i at cycle k.
- x_a(k-1,i) = previous analysis state.
- M = numerical model.
- k = assimilation cycle.

In JOVIAN-AP, the model uses the rotating shallow-water equations.

6.1 Mass Conservation

dh/dt + d(hu)/dx + d(hv)/dy = 0

6.2 Zonal Momentum

du/dt + udu/dx + vdu/dy - fv = -g_primedh/dx

6.3 Meridional Momentum

dv/dt + udv/dx + vdv/dy + fu = -g_primedh/dy

The Coriolis parameter is represented using the beta-plane approximation:

f(y) = f0 + beta*y

where:

- f0 = reference Coriolis parameter.
- beta = meridional variation of the Coriolis parameter.
- y = meridional coordinate.

Each ensemble member is advanced using the numerical model.

The different initial states generate different forecast states.

This produces an ensemble of atmospheric forecasts.

---

7. ENSEMBLE COVARIANCE

After advancing all ensemble members, the ensemble mean is calculated:

x_mean_f = (1/N) * sum(x_f(i))

The deviation of each member from the mean is called an ensemble anomaly:

X_prime(i) = x_f(i) - x_mean_f

The anomaly matrix is:

X_prime = [X_prime(1), X_prime(2), ..., X_prime(N)]

The forecast covariance is estimated using:

P_f = (1/(N-1)) * X_prime * X_prime_transpose

This equation is fundamental to EnKF.

It describes how uncertainty varies across the atmospheric state.

7.1 Physical Meaning of Covariance

Consider two atmospheric grid locations.

If their velocity anomalies tend to increase together, their covariance is positive.

If one tends to increase while the other decreases, their covariance is negative.

If no consistent linear relationship exists, their covariance is approximately zero.

The covariance between state components i and j is:

P_ij = (1/(N-1)) * sum(
(x_i(n) - x_mean_i) *
(x_j(n) - x_mean_j)
)

This relationship allows an observation at one location to influence other locations.

For example, an observation of zonal velocity may influence neighbouring zonal velocity values.

It may also influence meridional velocity or layer thickness through cross-variable covariance.

However, incorrect ensemble correlations can produce physically incorrect analysis increments.

---

8. OBSERVATION REPRESENTATION

The observation model is:

y = Hx + epsilon

where:

- y = observation vector.
- H = observation operator.
- x = complete atmospheric state.
- epsilon = observation error.

The observation-error covariance is:

R = E[epsilon * epsilon_transpose]

For independent observations with equal uncertainty:

R = sigma_o^2 * I

where:

- sigma_o = observation-error standard deviation.
- I = identity matrix.

In the first JOVIAN-AP EnKF experiment, observations will initially be generated for zonal velocity at selected locations.

Synthetic observations will be generated from a designated reference atmospheric state.

Controlled observation noise will then be added.

This provides a controlled environment where the reference solution is known.

Synthetic observations must not be described as actual spacecraft measurements.

---

9. THE ENKF ANALYSIS EQUATION

The Kalman gain is:

K = P_f * H_transpose *
inverse(H * P_f * H_transpose + R)

The analysis ensemble mean is:

x_mean_a = x_mean_f + K*d

where the innovation is:

d = y - H*x_mean_f

The Kalman gain determines how strongly the innovation modifies the forecast.

If observation uncertainty is small relative to forecast uncertainty, observations generally receive greater weight.

If observation uncertainty is large, the forecast generally receives greater weight.

This is the fundamental mechanism through which EnKF combines model and observation information.

---

10. STOCHASTIC ENKF AND DETERMINISTIC ENKF

There are several EnKF formulations.

Two important approaches are stochastic EnKF and deterministic ensemble-transform methods.

10.1 Stochastic EnKF

In stochastic EnKF, individual ensemble members are updated using perturbed observations.

The update is:

x_a(i) = x_f(i) + K * (y(i) - H*x_f(i))

where:

y(i) = y + epsilon(i)

The observation perturbations are generated using the prescribed observation-error statistics.

This introduces randomness into the individual analysis updates.

10.2 Deterministic EnKF

Deterministic ensemble methods update ensemble members without adding random observation perturbations.

The Ensemble Transform Kalman Filter (ETKF) is one such method.

It updates the ensemble mean and transforms ensemble anomalies in ensemble space.

For JOVIAN-AP, ETKF is proposed as the primary ensemble assimilation method.

The motivation is to obtain a reproducible analysis transformation while retaining an ensemble representation of uncertainty.

---

11. ENSEMBLE TRANSFORM KALMAN FILTER (ETKF)

ETKF is a deterministic ensemble-based Kalman filtering method.

Instead of directly manipulating the complete model-space covariance matrix, it performs the analysis using matrices in ensemble space.

This is useful when the atmospheric state contains many grid points but the ensemble size is relatively small.

Let the forecast anomaly matrix be:

X_prime = [
x_f(1) - x_mean_f,
...,
x_f(N) - x_mean_f
]

Define the normalised anomaly matrix:

A = X_prime / sqrt(N-1)

Then:

P_f = A * A_transpose

Define the observation-space anomaly matrix:

Y_prime = H * A

The ensemble-space matrix is:

C = I + Y_prime_transpose * inverse(R) * Y_prime

The analysis ensemble-mean weights are:

w_a = inverse(C) * Y_prime_transpose * inverse(R) * d

The analysis mean becomes:

x_mean_a = x_mean_f + A*w_a

A symmetric square-root transform is:

T = inverse_square_root(C)

The analysis anomalies are:

A_a = A*T

The analysis ensemble is reconstructed using the updated mean and anomalies.

The implementation must ensure that the transformed anomalies have zero ensemble mean.

These equations form the mathematical foundation of the planned ETKF implementation.

---

12. WHY ENKF IS USEFUL FOR JOVIAN-AP

EnKF can estimate spatial and cross-variable relationships from the ensemble.

This allows observations to influence regions where direct measurements are unavailable.

For example, suppose an observation indicates that a zonal jet is stronger than the model forecast predicts.

If the ensemble represents a consistent spatial relationship between the jet centre and neighbouring regions, the analysis can distribute the observational correction through the estimated covariance.

This is particularly useful for investigating:

1. Sparse atmospheric observations.
2. Uncertainty in atmospheric initial conditions.
3. Relationships between velocity components.
4. Observation-placement sensitivity.
5. Forecast uncertainty.
6. Atmospheric reconstruction.

However, the effectiveness of EnKF depends strongly on ensemble quality.

---

13. LIMITATIONS OF ENKF

13.1 Finite Ensemble Size

Ensemble covariance is estimated using a limited number of simulations.

A small ensemble may produce unreliable covariance estimates.

It may also generate spurious long-distance correlations.

13.2 Covariance Localisation

Localisation reduces the influence of unreliable long-distance correlations.

A localisation procedure can be represented as:

P_localised = P_f elementwise_multiply L

where:

- P_f = ensemble covariance.
- L = localisation matrix.

The localisation scale must be investigated through sensitivity experiments.

13.3 Ensemble Inflation

Repeated assimilation may reduce ensemble spread excessively.

This is called ensemble collapse or filter inbreeding.

Multiplicative inflation can be represented as:

X_inflated = lambda * X_prime

where lambda is the inflation factor.

The appropriate inflation factor must be determined experimentally.

13.4 Nonlinear Dynamics

The atmospheric model is nonlinear.

EnKF uses statistical approximations based on forecast covariance.

Strongly nonlinear evolution and non-Gaussian uncertainty can reduce the accuracy of these approximations.

13.5 Physical Admissibility

An unconstrained analysis update can produce physically implausible states.

For example:

h <= 0

would violate the positive layer-thickness requirement.

Therefore, the physical validity of the analysed atmospheric state must be checked.

Any constraints or corrections applied after assimilation must be documented because they can modify the statistical analysis.

---

14. JOVIAN ZONAL JET RECONSTRUCTION EXPERIMENT

The first major EnKF experiment will investigate reconstruction of an idealised zonal jet.

14.1 Reference State

Generate an idealised zonal jet using a prescribed initial velocity profile:

u(y) = U0 * exp(-((y-y0)/L)^2)

The reference state will include the corresponding velocity and layer-thickness fields.

Its dynamical consistency will be investigated before using it as a benchmark.

14.2 Ensemble Generation

Generate multiple atmospheric initial states using controlled perturbations.

Investigate different ensemble sizes and perturbation amplitudes.

14.3 Forecast

Advance every ensemble member using the numerical atmospheric model.

Calculate ensemble mean and covariance.

14.4 Observation Generation

Sample zonal velocity from selected locations of the reference state.

Add controlled observation noise.

Investigate different observation densities and spatial distributions.

14.5 Assimilation

Apply the ETKF analysis.

Update the ensemble mean and anomalies.

14.6 Verification

Compare the reconstructed state with the reference state.

Calculate:

- Root Mean Square Error.
- Mean Absolute Error.
- Forecast bias.
- Innovation statistics.
- Ensemble spread.

14.7 Forecast Evaluation

Advance the assimilated ensemble and compare its subsequent forecast against the free-running forecast.

This determines whether assimilation improves prediction rather than simply fitting the available observations.

---

15. JOVIAN-AP COMPUTATIONAL ARCHITECTURE

The project separates numerical atmospheric simulation from data assimilation and verification.

OpenFOAM Responsibilities

- Numerical fluid-flow simulation.
- Atmospheric state evolution.
- Spatial discretisation.
- Numerical solution of the governing equations.

Python Responsibilities

- Ensemble generation.
- Observation generation.
- Observation operators.
- Data assimilation.
- Ensemble statistics.
- Forecast verification.
- Sensitivity analysis.
- Scientific visualisation.

The planned repository structure is:

jovian-ap/
|
|-- config/
|
|-- docs/
|   |-- ENSEMBLE_KALMAN_FILTER.md
|
|-- openfoam/
|
|-- src/
|   |-- assimilation/
|   |   |-- innovation.py
|   |   |-- nudging.py
|   |   |-- optimal_interpolation.py
|   |   |-- enkf.py
|   |
|   |-- model/
|   |
|   |-- observations/
|   |
|   |-- verification/
|
|-- tests/
|
|-- README.md
|-- RESEARCH_PLAN.md

This represents the intended architecture. Individual components will be implemented and verified progressively.

---

16. PLANNED RESEARCH EXPERIMENTS

Experiment| Objective
E1| Reconstruct a zonal jet using sparse observations.
E2| Investigate the influence of observation density.
E3| Study the effect of observation uncertainty.
E4| Investigate ensemble-size sensitivity.
E5| Examine covariance localisation.
E6| Examine ensemble inflation.
E7| Investigate reconstruction of idealised vortices.
E8| Compare free forecast, nudging, OI and ETKF.
E9| Evaluate forecast improvement after assimilation.

These are proposed experiments. Their results have not yet been established.

---

17. SCIENTIFIC VERIFICATION

Successful execution does not automatically establish scientific validity.

JOVIAN-AP will use five verification levels.

Level 1: Software Verification

- Syntax checking.
- Function-level testing.
- Input validation.
- Numerical stability checks.

Level 2: Mathematical Verification

- Analytical covariance tests.
- Verification of the Kalman update.
- Verification of ensemble mean.
- Verification of anomaly transformations.
- Comparison with analytical test cases.

Level 3: Numerical Verification

- Grid-resolution sensitivity.
- Time-step sensitivity.
- Ensemble-size convergence.
- Observation-density sensitivity.

Level 4: Physical Verification

- Positive layer thickness.
- Physically plausible velocity fields.
- Mass conservation.
- Consistency with governing equations.
- Examination of spurious analysis increments.

Level 5: Scientific Evaluation

- Reconstruction accuracy.
- Forecast improvement.
- Uncertainty calibration.
- Robustness under sparse observations.
- Comparison with alternative assimilation methods.

Every experiment should document its configuration, random seed, numerical settings and evaluation criteria.

---

18. EXPECTED RESEARCH CONTRIBUTIONS

The intended contribution of the EnKF component is to develop and evaluate an ensemble-based framework for reconstructing idealised rotating atmospheric flows under incomplete observational coverage.

The investigation aims to establish:

1. How ensemble-derived covariance distributes observational information across a spatial atmospheric field.
2. How ensemble size influences reconstruction accuracy.
3. How observation density and uncertainty affect assimilation performance.
4. How localisation and inflation influence ensemble reliability.
5. Whether ensemble-based assimilation improves forecasts of idealised zonal jets and vortices.
6. How ETKF compares with simpler data-assimilation approaches.

These are research objectives, not established results.

---

19. SCOPE AND LIMITATIONS

The initial JOVIAN-AP framework is an idealised regional rotating shallow-water modelling and data-assimilation study.

It is not:

- A complete three-dimensional compressible model of Jupiter.
- A global operational atmospheric prediction system.
- A direct real-time assimilation system for spacecraft observations.

Synthetic observations and idealised reference states will be used initially to establish and verify the methodology.

The results must be interpreted within the assumptions and limitations of the numerical model.

Future extensions may investigate more realistic atmospheric physics, additional observational variables, improved covariance modelling and actual observational datasets.

---

20. CONCLUSION

The Ensemble Kalman Filter provides a framework for combining numerical atmospheric forecasts with incomplete observations while estimating uncertainty from an ensemble of possible model states.

Its main advantage is its ability to estimate spatial and cross-variable relationships from the ensemble rather than relying entirely on a prescribed background covariance.

For JOVIAN-AP, the proposed ETKF implementation will investigate the reconstruction and prediction of idealised Jovian zonal jets and vortices.

The central research objective is not simply to produce an assimilated atmospheric field.

It is to determine when, why and under what conditions ensemble-based data assimilation improves the reconstruction and prediction of rotating atmospheric flows.

The reliability of the framework will be evaluated through mathematical verification, numerical experiments, physical consistency checks and controlled comparisons with alternative assimilation methods.

---

Document: ENSEMBLE_KALMAN_FILTER.md

Project: JOVIAN-AP

Status: Theoretical and methodological foundation.

Implementation: ETKF implementation and experimental validation are planned. Results are not yet established.