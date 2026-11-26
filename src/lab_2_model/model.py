"""Queueing model and economic optimization for laboratory assignment 2."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, exp, fsum, isfinite, lgamma, log


def _validate_server_count(server_count: int) -> None:
    if isinstance(server_count, bool) or not isinstance(server_count, int):
        raise TypeError("server_count must be a positive integer")
    if server_count < 1:
        raise ValueError("server_count must be a positive integer")


@dataclass(frozen=True)
class ModelParameters:
    """Arrival, service, and economic parameters; monetary rates are per day."""

    arrival_rate: float = 8.0
    service_rate: float = 2.3
    reward_per_request: float = 220.0
    rejection_loss_per_request: float = 120.0
    operating_cost_per_server: float = 30.0
    idle_loss_per_server: float = 60.0
    capital_cost_per_added_server: float = 40_000.0
    initial_servers: int = 3

    def __post_init__(self) -> None:
        positive_values = {
            "arrival_rate": self.arrival_rate,
            "service_rate": self.service_rate,
        }
        nonnegative_values = {
            "reward_per_request": self.reward_per_request,
            "rejection_loss_per_request": self.rejection_loss_per_request,
            "operating_cost_per_server": self.operating_cost_per_server,
            "idle_loss_per_server": self.idle_loss_per_server,
            "capital_cost_per_added_server": self.capital_cost_per_added_server,
        }
        for name, value in positive_values.items():
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be a finite positive number")
        for name, value in nonnegative_values.items():
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name} must be a finite nonnegative number")
        _validate_server_count(self.initial_servers)


@dataclass(frozen=True)
class StationaryMetrics:
    probabilities: tuple[float, ...]
    blocking_probability: float
    relative_throughput: float
    accepted_rate: float
    mean_busy_servers: float
    utilization: float
    mean_idle_servers: float


@dataclass(frozen=True)
class StaffingEvaluation:
    server_count: int
    stationary: StationaryMetrics
    revenue_per_day: float
    operating_cost_per_day: float
    idle_loss_per_day: float
    rejection_loss_per_day: float
    total_cost_per_day: float
    net_efficiency_per_day: float


@dataclass(frozen=True)
class OptimizationResult:
    evaluations: tuple[StaffingEvaluation, ...]
    optimal: StaffingEvaluation


@dataclass(frozen=True)
class DynamicResult:
    times: tuple[float, ...]
    probabilities: tuple[tuple[float, ...], ...]


DEFAULT_PARAMETERS = ModelParameters()


def stationary_probabilities(
    server_count: int,
    parameters: ModelParameters = DEFAULT_PARAMETERS,
) -> tuple[float, ...]:
    """Return Erlang loss-system state probabilities using scaled weights."""
    _validate_server_count(server_count)
    offered_load = parameters.arrival_rate / parameters.service_rate
    if not isfinite(offered_load):
        raise ValueError("arrival_rate / service_rate must be finite")

    log_load = log(offered_load)
    log_weights = tuple(
        state * log_load - lgamma(state + 1) for state in range(server_count + 1)
    )
    max_log_weight = max(log_weights)
    weights = tuple(exp(weight - max_log_weight) for weight in log_weights)
    normalizer = fsum(weights)
    return tuple(weight / normalizer for weight in weights)


def stationary_metrics(
    server_count: int,
    parameters: ModelParameters = DEFAULT_PARAMETERS,
) -> StationaryMetrics:
    """Calculate stationary loss, throughput, occupancy, and utilization."""
    probabilities = stationary_probabilities(server_count, parameters)
    blocking_probability = probabilities[-1]
    accepted_rate = parameters.arrival_rate * (1.0 - blocking_probability)
    mean_busy_servers = fsum(
        state * probability for state, probability in enumerate(probabilities)
    )
    return StationaryMetrics(
        probabilities=probabilities,
        blocking_probability=blocking_probability,
        relative_throughput=1.0 - blocking_probability,
        accepted_rate=accepted_rate,
        mean_busy_servers=mean_busy_servers,
        utilization=mean_busy_servers / server_count,
        mean_idle_servers=server_count - mean_busy_servers,
    )


def evaluate_staffing(
    server_count: int,
    parameters: ModelParameters = DEFAULT_PARAMETERS,
) -> StaffingEvaluation:
    """Calculate daily income, losses, and net efficiency for a staffing level."""
    stationary = stationary_metrics(server_count, parameters)
    revenue = parameters.reward_per_request * stationary.accepted_rate
    operating_cost = parameters.operating_cost_per_server * server_count
    idle_loss = parameters.idle_loss_per_server * stationary.mean_idle_servers
    rejection_loss = (
        parameters.rejection_loss_per_request
        * parameters.arrival_rate
        * stationary.blocking_probability
    )
    total_cost = operating_cost + idle_loss + rejection_loss
    return StaffingEvaluation(
        server_count=server_count,
        stationary=stationary,
        revenue_per_day=revenue,
        operating_cost_per_day=operating_cost,
        idle_loss_per_day=idle_loss,
        rejection_loss_per_day=rejection_loss,
        total_cost_per_day=total_cost,
        net_efficiency_per_day=revenue - total_cost,
    )


def optimize_staffing(
    parameters: ModelParameters = DEFAULT_PARAMETERS,
) -> OptimizationResult:
    """Find the globally optimal integer staffing with an economic upper bound."""
    evaluations: list[StaffingEvaluation] = []
    server_count = 1
    best: StaffingEvaluation | None = None

    while True:
        upper_bound = (
            parameters.reward_per_request * parameters.arrival_rate
            - parameters.operating_cost_per_server * server_count
        )
        if (
            best is not None
            and server_count > parameters.initial_servers
            and upper_bound < best.net_efficiency_per_day
        ):
            break

        evaluation = evaluate_staffing(server_count, parameters)
        evaluations.append(evaluation)
        if (
            best is None
            or evaluation.net_efficiency_per_day > best.net_efficiency_per_day
        ):
            best = evaluation
        server_count += 1

    if best is None:
        raise ArithmeticError("staffing optimization evaluated no candidates")
    return OptimizationResult(tuple(evaluations), best)


def payback_days(
    baseline: StaffingEvaluation,
    optimized: StaffingEvaluation,
    parameters: ModelParameters = DEFAULT_PARAMETERS,
) -> float | None:
    """Return capital payback time, or None when daily efficiency does not improve."""
    daily_improvement = (
        optimized.net_efficiency_per_day - baseline.net_efficiency_per_day
    )
    if daily_improvement <= 0:
        return None

    added_servers = max(0, optimized.server_count - baseline.server_count)
    investment = parameters.capital_cost_per_added_server * added_servers
    return investment / daily_improvement


def dynamic_probabilities(
    server_count: int,
    parameters: ModelParameters = DEFAULT_PARAMETERS,
    duration_days: float = 1.0,
    time_step_days: float = 0.01,
) -> DynamicResult:
    """Integrate the transient Erlang equations from the empty-system state."""
    _validate_server_count(server_count)
    if not isfinite(duration_days) or duration_days <= 0:
        raise ValueError("duration_days must be a finite positive number")
    if not isfinite(time_step_days) or time_step_days <= 0:
        raise ValueError("time_step_days must be a finite positive number")

    max_exit_rate = parameters.arrival_rate + server_count * parameters.service_rate
    stable_step = 0.1 / max_exit_rate
    step_count = ceil(duration_days / min(time_step_days, stable_step))
    step = duration_days / step_count

    def derivative(state_probabilities: tuple[float, ...]) -> tuple[float, ...]:
        derivatives: list[float] = []
        for state in range(server_count + 1):
            arrival_inflow = (
                parameters.arrival_rate * state_probabilities[state - 1]
                if state > 0
                else 0.0
            )
            service_inflow = (
                (state + 1) * parameters.service_rate * state_probabilities[state + 1]
                if state < server_count
                else 0.0
            )
            arrival_outflow = (
                parameters.arrival_rate * state_probabilities[state]
                if state < server_count
                else 0.0
            )
            service_outflow = (
                state * parameters.service_rate * state_probabilities[state]
            )
            derivatives.append(
                arrival_inflow + service_inflow - arrival_outflow - service_outflow
            )
        return tuple(derivatives)

    def add_scaled(
        values: tuple[float, ...],
        increments: tuple[float, ...],
        scale: float,
    ) -> tuple[float, ...]:
        return tuple(
            value + scale * increment
            for value, increment in zip(values, increments, strict=True)
        )

    current = (1.0,) + (0.0,) * server_count
    times = [0.0]
    probability_rows = [current]

    for step_index in range(1, step_count + 1):
        first = derivative(current)
        second = derivative(add_scaled(current, first, step / 2))
        third = derivative(add_scaled(current, second, step / 2))
        fourth = derivative(add_scaled(current, third, step))
        next_state = tuple(
            probability + step / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            for probability, k1, k2, k3, k4 in zip(
                current, first, second, third, fourth, strict=True
            )
        )
        if any(
            probability < -1e-12 or not isfinite(probability)
            for probability in next_state
        ):
            raise ArithmeticError(
                "transient integration produced invalid probabilities"
            )
        clamped_state = tuple(max(0.0, probability) for probability in next_state)
        total_probability = fsum(clamped_state)
        if total_probability <= 0:
            raise ArithmeticError("transient state probabilities cannot be normalized")
        current = tuple(
            probability / total_probability for probability in clamped_state
        )
        times.append(step_index * step)
        probability_rows.append(current)

    times[-1] = duration_days
    return DynamicResult(tuple(times), tuple(probability_rows))
