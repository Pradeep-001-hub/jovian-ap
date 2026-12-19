JOVIAN-AP

Ensemble Transform Kalman Filter (ETKF): Validation Plan

Project: Jovian Atmospheric Observation, Reconstruction and Prediction System
Research area: Geophysical Fluid Dynamics, Numerical Modelling and Data Assimilation
Method: Ensemble Transform Kalman Filter (ETKF)

---

1. Purpose of Validation

The purpose of this validation stage is to establish whether the ETKF implementation behaves consistently with its mathematical formulation and whether it can improve the reconstruction of an idealised atmospheric state using incomplete observational information.

The validation process will be conducted before connecting ETKF to the complete rotating shallow-water model.

The validation has two distinct objectives:

1. Numerical verification of the ETKF algorithm.
2. Scientific evaluation of its atmospheric-state reconstruction capability.

Passing software tests alone is not sufficient to establish scientific validity.

---

2. Mathematical Foundation

Let the forecast ensemble contain N members:

X_f = [x_f(1), x_f(2), ..., x_f(N)]

Each member represents a possible atmospheric state.

The ensemble mean is:

x_bar_f = (1/N) * sum(x_f(i))

The ensemble perturbations are:

X_prime = X_f - x_bar_f

The forecast covariance is:

P_f = X_prime * X_prime_transpose / (N - 1)

The observations are represented by:

y = H(x) + epsilon

where:

- y represents observations.
- H represents the observation operator.
- epsilon represents observation error.

The innovation is:

d = y - H(x_bar_f)

The ETKF calculates an updated ensemble mean and updated ensemble perturbations.

The analysis mean is:

x_bar_a = x_bar_f + A * w_a

where:

A = X_prime_transpose / sqrt(N - 1)

The ensemble-space matrix is:

C = I + Y_transpose * R_inverse * Y

where:

Y = H * A

The analysis weights are:

w_a = C_inverse * Y_transpose * R_inverse * d

The symmetric ensemble transform is:

T = C^(-1/2)

The transformed perturbations are:

A_a = A * T

The resulting analysis ensemble is:

X_a = x_bar_a + sqrt(N - 1) * transpose(A_a)

This formulation is the mathematical basis of the initial JOVIAN-AP ETKF implementation.

---

3. Validation Architecture

Validation will be divided into five stages.

Stage| Validation activity| Main objective
1| Statistical verification| Verify ensemble statistics
2| Mathematical verification| Verify the ETKF analysis equations
3| Observation experiments| Evaluate observation influence
4| Atmospheric reconstruction| Reconstruct idealised zonal jets
5| Forecast evaluation| Evaluate improvement after assimilation

Each stage must be completed before claiming that the corresponding capability has been demonstrated.

---

4. Stage 1: Statistical Verification

The first stage evaluates the statistical properties of the forecast and analysis ensembles.

4.1 Ensemble Mean

The ensemble mean must equal the arithmetic average of all ensemble members.

Validation condition:

x_bar = mean(X)

The implementation must correctly calculate the mean independently for every state variable.

4.2 Ensemble Perturbations

The perturbations must be calculated relative to the ensemble mean.

Validation condition:

mean(X_prime) = 0

Numerically, the residual should be close to machine precision for ordinary test inputs.

4.3 Ensemble Covariance

The sample covariance must be:

P = X_prime * X_prime_transpose / (N - 1)

The covariance matrix must satisfy:

- Symmetry.
- Positive semidefiniteness.
- Correct dimensions.

These properties are essential because the ensemble covariance determines how observational information influences the atmospheric state.

---

5. Stage 2: Mathematical Verification

This stage evaluates the ETKF analysis transformation.

5.1 Analysis Mean

The analysis mean must follow:

x_bar_a = x_bar_f + A * w_a

A controlled observation experiment will be used to verify the direction and magnitude of the update.

The analysis should move towards an observation when the forecast and observation differ and the forecast has uncertainty in the observed direction.

The update should not be assumed to improve every individual state component.

5.2 Ensemble Mean Preservation

After the ensemble transformation, the arithmetic mean of the analysis members must agree with the calculated analysis mean.

Validation condition:

mean(X_a) = x_bar_a

5.3 Analysis Covariance

The analysis covariance must be consistent with the ETKF transform.

In ensemble space:

C = I + Y_transpose * R_inverse * Y

The transformed ensemble must represent the corresponding reduced uncertainty in the observed directions.

The reduction need not be identical in every state variable.

5.4 Limiting Behaviour

Two important limiting experiments will be investigated.

Experiment A: Very uncertain observations

When observation error becomes extremely large:

R -> infinity

The observational influence should approach zero.

Therefore:

x_bar_a -> x_bar_f

Experiment B: Highly informative observations

When observation error becomes very small, the analysis should increasingly reflect the observational information in directions represented by the ensemble.

This does not mean that every state component becomes exactly equal to an observation.

---

6. Stage 3: Observation Experiments

The next stage investigates how observational information affects reconstruction.

6.1 Observation Location

An observation will be placed at a known model-grid location.

The observation operator will extract the corresponding state component.

The experiment will evaluate whether the analysis responds correctly to that observation.

6.2 Observation Error

Different observation-error levels will be tested.

The expected behaviour is:

- Low observation error: stronger observational influence.
- High observation error: weaker observational influence.

The forecast uncertainty and ensemble structure must also be considered when interpreting the result.

6.3 Observation Density

The number of observations will be varied.

Experiments will compare:

- Very sparse observations.
- Moderately distributed observations.
- Dense observations.

The purpose is to determine how observational coverage affects atmospheric reconstruction.

More observations do not automatically guarantee better reconstruction if their errors, locations or correlations are poorly represented.

6.4 Observation Noise

Synthetic observation noise will be varied systematically.

The reference atmospheric state will remain unchanged while observation uncertainty changes.

This isolates the influence of observation quality.

---

7. Stage 4: Idealised Jovian Zonal-Jet Reconstruction

This is the first major atmospheric application of ETKF.

7.1 Physical Background

Jupiter exhibits alternating eastward and westward zonal atmospheric jets.

A zonal jet is a large-scale flow predominantly directed along the planetary east-west direction.

The beta-plane approximation represents the variation of the Coriolis parameter with meridional position:

f(y) = f0 + beta*y

This provides an idealised framework for studying rotating atmospheric flow.

7.2 Reference State

A prescribed zonal velocity field will be constructed.

The reference state will contain:

- Alternating eastward and westward flow regions.
- A meridional velocity component.
- A layer-thickness field.

The prescribed field will serve as the reference for reconstruction experiments.

It must not automatically be described as an exact balanced solution of the shallow-water equations.

7.3 Forecast Ensemble

An ensemble of imperfect atmospheric states will be generated.

Each member will contain controlled perturbations relative to the reference state.

The ensemble will represent uncertainty in the initial atmospheric estimate.

The ensemble generation method, perturbation amplitude and spatial structure must be documented.

7.4 Synthetic Observations

Observations will be sampled from the reference state.

Controlled random noise will be added according to a specified observation-error model.

These observations represent idealised measurements.

They are not actual spacecraft observations of Jupiter.

7.5 Assimilation

The ETKF will update the forecast ensemble using the synthetic observations.

The resulting analysis ensemble will be compared against the reference state.

The comparison will include:

- Forecast ensemble mean.
- Analysis ensemble mean.
- Reference atmospheric field.
- Spatial reconstruction error.

---

8. Stage 5: Forecast Evaluation

Assimilation should not be evaluated only at the instant of analysis.

The next question is whether the improved analysis produces a more accurate subsequent forecast.

The following experiments will be conducted:

1. Generate an imperfect forecast ensemble.
2. Assimilate synthetic observations.
3. Continue the forecast from the analysis ensemble.
4. Compare the resulting forecast with a reference solution.

Two forecast pathways will be compared:

Path A: Free forecast

The forecast continues without assimilation.

Path B: Assimilated forecast

The forecast continues from the ETKF analysis.

The purpose is to determine whether assimilation improves the subsequent forecast.

An improved analysis does not guarantee a better forecast at every later time.

---

9. Scientific Evaluation Metrics

The following metrics will be used.

9.1 Root Mean Square Error

RMSE = sqrt(mean((model - reference)^2))

RMSE measures the overall magnitude of reconstruction error.

9.2 Mean Absolute Error

MAE = mean(abs(model - reference))

MAE measures the average absolute difference.

9.3 Mean Bias

Bias = mean(model - reference)

Bias measures systematic overestimation or underestimation.

9.4 Ensemble Spread

The ensemble spread measures the dispersion of ensemble members around their mean.

For a state vector:

Spread = sqrt(trace(P))

This provides a summary of ensemble uncertainty.

Spread must be interpreted alongside actual forecast error.

A small spread does not necessarily mean an accurate forecast.

9.5 Innovation

Innovation = observation - forecast_observation

Innovation measures the disagreement between the observations and the forecast.

9.6 Analysis Improvement

The relative RMSE improvement is:

Improvement (%) =
100 * (RMSE_forecast - RMSE_analysis)
/ RMSE_forecast

A positive value indicates that analysis RMSE is lower than forecast RMSE.

A negative value indicates that analysis RMSE is higher.

---

10. Ensemble Size Sensitivity

The ETKF depends on ensemble-derived covariance.

Therefore, ensemble size is an important experimental parameter.

The following ensemble sizes are proposed:

- 10 members.
- 20 members.
- 30 members.
- 50 members.
- 100 members.

These are planned experimental values, not established optimal choices.

The experiments will investigate:

- Reconstruction accuracy.
- Ensemble spread.
- Computational cost.
- Sensitivity to random ensemble generation.

Small ensembles can produce unreliable covariance estimates, especially in high-dimensional atmospheric systems.

---

11. Covariance Localisation

Finite ensembles can produce spurious long-distance correlations.

For this reason, localisation will be investigated after the basic ETKF has been validated.

Localisation reduces the influence of distant or statistically unreliable correlations.

A spatial localisation function may be introduced:

L(r) = localisation_function(r)

The localisation function will be selected and documented before implementation.

The experiment will compare:

- ETKF without localisation.
- ETKF with localisation.

The purpose is to determine whether localisation improves reconstruction reliability.

Localisation is not included in the initial ETKF implementation.

---

12. Covariance Inflation

Ensemble spread can become too small during repeated assimilation cycles.

This is known as ensemble underdispersion.

A multiplicative inflation approach can be investigated:

X_prime_inflated = sqrt(lambda) * X_prime

where:

lambda >= 1

Inflation increases ensemble perturbation amplitude.

The experiments will investigate whether inflation improves the relationship between ensemble spread and actual forecast error.

Inflation will not be applied automatically without experimental justification.

---

13. Comparison with Other Assimilation Methods

ETKF will eventually be compared with the other JOVIAN-AP approaches.

Method| Main characteristic
Free forecast| No observational correction
Nudging| Gradual relaxation towards observations
Optimal Interpolation| Uses prescribed background covariance
ETKF| Estimates covariance from an ensemble

The comparison will use identical:

- Reference atmospheric states.
- Observation locations.
- Observation values.
- Observation-error assumptions.
- Forecast periods.
- Evaluation metrics.

This is necessary to make the comparison scientifically meaningful.

No method will be declared superior before the experiments are completed.

---

14. Physical Admissibility

The shallow-water model requires physically meaningful layer thickness.

For the layer thickness field:

h > 0

The analysis must be checked for negative or nonphysical values.

The initial ETKF implementation does not yet enforce positivity.

A physical constraint strategy will therefore be investigated before coupling ETKF to the full shallow-water model.

The effects of any constraint must be documented because modifying an analysis after assimilation can alter its statistical properties.

---

15. Reproducibility

Every experiment must record:

- Random seed.
- Ensemble size.
- Observation locations.
- Observation-error standard deviation.
- Ensemble perturbation amplitude.
- Assimilation configuration.
- Grid dimensions.
- Forecast duration.
- Numerical time step.
- Evaluation metrics.

This will allow experiments to be repeated and compared.

Synthetic observations and reference states must be clearly distinguished from real planetary measurements.

---

16. Validation Acceptance Criteria

The ETKF validation stage will be considered complete only when the following conditions have been investigated.

Validation requirement| Acceptance condition
Ensemble mean| Correct arithmetic mean
Ensemble perturbations| Zero ensemble-mean perturbation
Covariance| Symmetric and positive semidefinite
Analysis mean| Consistent with ETKF equations
Analysis ensemble| Preserves calculated analysis mean
Observation response| Consistent with observation uncertainty
Large observation error| Analysis approaches forecast
Reconstruction| Quantified against reference state
Forecast evaluation| Free and assimilated forecasts compared
Reproducibility| Experiment configuration recorded

Passing these conditions establishes numerical and experimental evidence for the implemented method. It does not prove that the model reproduces the full complexity of Jupiter's atmosphere.

---

17. Planned Development Sequence

The implementation will proceed in the following order.

1. Complete ETKF unit tests.
2. Verify ensemble statistics.
3. Verify analysis mean and covariance.
4. Build a controlled linear observation experiment.
5. Generate an idealised zonal-jet reference field.
6. Construct a perturbed forecast ensemble.
7. Generate synthetic observations.
8. Perform ETKF reconstruction.
9. Calculate reconstruction metrics.
10. Investigate ensemble-size sensitivity.
11. Investigate localisation and inflation.
12. Integrate ETKF with the rotating shallow-water forecast model.
13. Compare ETKF with nudging and Optimal Interpolation.
14. Evaluate subsequent forecast improvement.

---

18. Research Significance

The ETKF component introduces ensemble-based uncertainty representation into JOVIAN-AP.

Instead of relying exclusively on one background-error covariance model, the ensemble provides an estimate of uncertainty based on the spread and relationships among forecast members.

This creates an opportunity to investigate how sparse observations influence different regions and variables of an idealised rotating atmospheric system.

The main research value is not simply implementing an assimilation algorithm.

It is evaluating the relationship between:

- Planetary rotation.
- Atmospheric flow structures.
- Observation coverage.
- Ensemble uncertainty.
- Data assimilation.
- Forecast predictability.

The resulting experiments will help establish the strengths and limitations of ensemble-based reconstruction for idealised Jovian atmospheric dynamics.

---

Document status: Validation methodology and planned experiments.
Implementation status: Initial ETKF module developed; validation experiments pending.
Scientific status: No reconstruction or forecast-improvement result is claimed until supported by numerical experiments.