# Титульный лист

**Наименование образовательной организации:** ______________________________

**Кафедра:** _______________________________________________________________

**Дисциплина:** Теория массового обслуживания

**Лабораторная работа № 2:** Моделирование системы массового обслуживания

**Вариант:** 3

**Выполнил(а), группа:** ___________________________________________________

**Проверил(а):** ___________________________________________________________

**Город, год:** ____________________________________________________________

---

# Отчет по лабораторной работе

## 1. Задание и исходные данные

Исследуется одноканальная по числу поступающих заявок СМО с отказами: в бригаде работают ремонтники, каждая заявка принимается, если свободен хотя бы один ремонтник, иначе получает отказ. Требуется исследовать динамику и стационарный режим, определить экономически оптимальный штат и срок окупаемости.

| Параметр | Значение |
| --- | --- |
| Интенсивность поступления λ | 8 заявок/сут |
| Интенсивность обслуживания μ | 2.3 заявок/(ремонтник·сут) |
| Доход qоб | 220.00 руб./заявку |
| Убыток от отказа qу | 120.00 руб./заявку |
| Содержание ремонтника qэ | 30.00 руб./(ремонтник·сут) |
| Потери от простоя qп | 60.00 руб./(ремонтник·сут) |
| Исходный штат | 3 ремонтника |
| Капитальные затраты | 40 000.00 руб./добавленного ремонтника |

## 2. Граф состояний и системы уравнений Эрланга

Состояние `S_k` означает занятость `k` из `n=3` ремонтников. Поступление переводит `S_k → S_(k+1)` с интенсивностью `λ`, а завершение обслуживания переводит `S_k → S_(k−1)` с интенсивностью `kμ`. В состоянии `S_n` входящая заявка получает отказ.

![Граф состояний исходной системы](figures/state_graph.png)

Для состояний `S_k` (занято `k` ремонтников) динамическая система:

$$\frac{dP_0}{dt}=-\lambda P_0+\mu P_1,$$
$$\frac{dP_k}{dt}=\lambda P_{k-1}-(\lambda+k\mu)P_k+(k+1)\mu P_{k+1},\quad 1\le k<n,$$
$$\frac{dP_n}{dt}=\lambda P_{n-1}-n\mu P_n,\qquad P_0(0)=1,\quad P_{k>0}(0)=0.$$

Для исходного штата подставляем `n=3`, `λ=8 сут⁻¹`, `μ=2.3 сут⁻¹`.

Стационарная система баланса и нормировки:

$$\lambda P_0=\mu P_1,$$
$$\lambda P_{k-1}+ (k+1)\mu P_{k+1}=(\lambda+k\mu)P_k,\quad 1\le k<n,$$
$$\lambda P_{n-1}=n\mu P_n,\qquad \sum_{k=0}^{n}P_k=1.$$

$$P_k=\frac{a^k/k!}{\sum_{j=0}^{n}a^j/j!},\quad a=\frac{\lambda}{\mu};\qquad P_{\mathrm{отк}}=P_n.$$
$$Q_{\mathrm{отн}}=1-P_n,\quad A=\lambda(1-P_n),\quad \overline{Z}=\sum_{k=0}^{n}kP_k,\quad K_{\mathrm{зан}}=\frac{\overline{Z}}{n}.$$

Экономический критерий на одни сутки:

$$G_{\mathrm{п}}(n)=q_{\mathrm{э}}n+q_{\mathrm{п}}(n-\overline{Z})+q_{\mathrm{у}}\lambda P_n,\qquad E(n)=q_{\mathrm{об}}A-G_{\mathrm{п}}(n).$$

Срок окупаемости увеличения штата: `T = 40000 · max(0, nопт − 3) / (E(nопт) − E(3))` суток, если прирост эффективности положителен; иначе мероприятие не окупается.

### Динамические вероятности в конце интервала

Численно интегрирована динамическая система из пустого состояния в течение 1 суток (интервал `0.00671141` суток).

| Состояние | Pₖ(t), t = 1 сут |
| --- | --- |
| S0 | 0.059875 |
| S1 | 0.201776 |
| S2 | 0.343743 |
| S3 | 0.394605 |

![Динамика вероятностей состояний](figures/dynamic_probabilities.png)

![Динамика загрузки и обслуживания](figures/dynamic_metrics.png)

### Стационарные характеристики исходного штата

| Состояние | Стационарная Pₖ |
| --- | --- |
| S0 | 0.057010 |
| S1 | 0.198294 |
| S2 | 0.344859 |
| S3 | 0.399837 |

| Показатель | Значение |
| --- | --- |
| Вероятность отказа | 0.399837 |
| Относительная пропускная способность | 0.600163 |
| Абсолютная пропускная способность, заявок/сут | 4.8013 |
| Среднее число занятых ремонтников | 2.0875 |
| Коэффициент занятости ремонтника | 0.695841 |
| Среднее число простаивающих ремонтников | 0.9125 |

![Стационарные вероятности состояний](figures/stationary_probabilities.png)

## 3. Экономическое сравнение и оптимальный штат

| Ремонтники | Отказ Pₙ | Принято, заявок/сут | Доход, руб./сут | Расходы и потери, руб./сут | Эффективность E, руб./сут |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.776699 | 1.7864 | 393.01 | 789.03 | -396.02 |
| 2 | 0.574609 | 3.4031 | 748.69 | 642.85 | 105.84 |
| 3 | 0.399837 | 4.8013 | 1 056.29 | 528.59 | 527.69 |
| 4 | 0.257986 | 5.9361 | 1 305.94 | 452.81 | 853.13 |
| 5 | 0.152161 | 6.7827 | 1 492.20 | 419.13 | 1 073.06 |
| 6 | 0.081059 | 7.3515 | 1 617.34 | 426.04 | 1 191.30 |
| 7 | 0.038718 | 7.6903 | 1 691.86 | 466.55 | 1 225.30 |
| 8 | 0.016555 | 7.8676 | 1 730.86 | 530.65 | 1 200.21 |
| 9 | 0.006358 | 7.9491 | 1 748.81 | 608.73 | 1 140.08 |
| 10 | 0.002206 | 7.9823 | 1 756.12 | 693.88 | 1 062.23 |
| 11 | 0.000697 | 7.9944 | 1 758.77 | 782.12 | 976.65 |
| 12 | 0.000202 | 7.9984 | 1 759.64 | 871.54 | 888.10 |
| 13 | 0.000054 | 7.9996 | 1 759.90 | 961.37 | 798.54 |
| 14 | 0.000013 | 7.9999 | 1 759.98 | 1 051.32 | 708.66 |
| 15 | 0.000003 | 8.0000 | 1 759.99 | 1 141.31 | 618.69 |
| 16 | 0.000001 | 8.0000 | 1 760.00 | 1 231.31 | 528.69 |
| 17 | 0.000000 | 8.0000 | 1 760.00 | 1 321.30 | 438.70 |

![Экономические показатели по числу ремонтников](figures/economic_optimization.png)

## 4. Вывод

Максимальная стационарная чистая эффективность достигается при **7 ремонтниках**: 1 225.30 руб./сут против 527.69 руб./сут при исходном штате из 3 человек. Прирост составляет 697.61 руб./сут.

Капитальные вложения для перехода к оптимальному штату: 160 000.00 руб.
Срок окупаемости: **229.36 суток**.

## Приложение. Листинги файлов программной среды

Исходные файлы, использованные для расчета и построения графиков:

### `__init__.py`

```python
"""Laboratory model for an Erlang loss system."""

from lab_2_model.cli import main

__all__ = ["main"]


if __name__ == "__main__":
    raise SystemExit(main())
```

### `model.py`

```python
"""Queueing model and economic optimization for laboratory assignment 2."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, exp, fsum, isfinite, lgamma, log


def _validate_server_count(server_count: int) -> None:
    if isinstance(server_count, bool) or not isinstance(server_count, int):
        raise ValueError("server_count must be a positive integer")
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
        state * log_load - lgamma(state + 1)
        for state in range(server_count + 1)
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
        if best is None or evaluation.net_efficiency_per_day > best.net_efficiency_per_day:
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
                (state + 1)
                * parameters.service_rate
                * state_probabilities[state + 1]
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
                arrival_inflow
                + service_inflow
                - arrival_outflow
                - service_outflow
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
            probability
            + step
            / 6
            * (k1 + 2 * k2 + 2 * k3 + k4)
            for probability, k1, k2, k3, k4 in zip(
                current, first, second, third, fourth, strict=True
            )
        )
        if any(probability < -1e-12 or not isfinite(probability) for probability in next_state):
            raise ArithmeticError("transient integration produced invalid probabilities")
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
```

### `plots.py`

```python
"""Plots for the report generated by the queueing model."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

from lab_2_model.model import (
    DynamicResult,
    ModelParameters,
    OptimizationResult,
)


def create_plots(
    output_directory: Path,
    parameters: ModelParameters,
    dynamic: DynamicResult,
    optimization: OptimizationResult,
) -> dict[str, Path]:
    """Create all report figures and return their paths by filename."""
    output_directory.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", font="DejaVu Sans")

    plots = {
        "state_graph.png": _plot_state_graph(output_directory, parameters),
        "dynamic_probabilities.png": _plot_dynamic_probabilities(
            output_directory, dynamic
        ),
        "dynamic_metrics.png": _plot_dynamic_metrics(
            output_directory, parameters, dynamic
        ),
        "stationary_probabilities.png": _plot_stationary_probabilities(
            output_directory, optimization
        ),
        "economic_optimization.png": _plot_economic_optimization(
            output_directory, optimization
        ),
    }
    return plots


def _save_figure(figure: plt.Figure, path: Path) -> Path:
    figure.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(figure)
    return path


def _plot_state_graph(output_directory: Path, parameters: ModelParameters) -> Path:
    server_count = parameters.initial_servers
    figure, axis = plt.subplots(figsize=(11, 3.8))

    for state in range(server_count):
        axis.annotate(
            "",
            xy=(state + 0.72, 0.16),
            xytext=(state + 0.28, 0.16),
            arrowprops={"arrowstyle": "->", "color": "#1b9e77", "lw": 1.8},
        )
        axis.text(state + 0.5, 0.27, r"$\lambda$", ha="center", color="#147a5e")
        axis.annotate(
            "",
            xy=(state + 0.28, -0.16),
            xytext=(state + 0.72, -0.16),
            arrowprops={"arrowstyle": "->", "color": "#d95f02", "lw": 1.8},
        )
        axis.text(
            state + 0.5,
            -0.34,
            rf"${state + 1}\mu$",
            ha="center",
            color="#a44900",
        )

    for state in range(server_count + 1):
        axis.scatter(
            state,
            0,
            s=950,
            color="#dceaf7" if state < server_count else "#f7d8d0",
            edgecolor="#284b63",
            linewidth=1.5,
            zorder=2,
        )
        axis.text(
            state,
            0,
            rf"$S_{state}$" + ("\nотказ" if state == server_count else ""),
            ha="center",
            va="center",
            zorder=3,
            fontsize=10,
        )

    axis.annotate(
        "поступившая заявка получает отказ",
        xy=(server_count, 0.43),
        xytext=(server_count, 0.82),
        ha="center",
        arrowprops={"arrowstyle": "->", "color": "#b22222", "lw": 1.6},
        color="#8f1d1d",
    )
    axis.set_xlim(-0.7, server_count + 0.7)
    axis.set_ylim(-0.65, 1.05)
    axis.set_title("Граф состояний СМО с отказами")
    axis.axis("off")
    return _save_figure(figure, output_directory / "state_graph.png")


def _plot_dynamic_probabilities(
    output_directory: Path, dynamic: DynamicResult
) -> Path:
    figure, axis = plt.subplots(figsize=(9, 5))
    for state in range(len(dynamic.probabilities[0])):
        axis.plot(
            dynamic.times,
            [row[state] for row in dynamic.probabilities],
            label=f"P{state}(t)",
        )
    axis.set(
        title="Динамика вероятностей состояний",
        xlabel="Время, сутки",
        ylabel="Вероятность",
        ylim=(-0.02, 1.02),
    )
    axis.legend(ncol=2)
    return _save_figure(figure, output_directory / "dynamic_probabilities.png")


def _plot_dynamic_metrics(
    output_directory: Path,
    parameters: ModelParameters,
    dynamic: DynamicResult,
) -> Path:
    server_count = len(dynamic.probabilities[0]) - 1
    mean_busy = [
        sum(state * probability for state, probability in enumerate(row))
        for row in dynamic.probabilities
    ]
    blocking = [row[-1] for row in dynamic.probabilities]
    accepted_rate = [
        parameters.arrival_rate * (1.0 - probability) for probability in blocking
    ]

    figure, left_axis = plt.subplots(figsize=(9, 5))
    left_axis.plot(
        dynamic.times,
        mean_busy,
        color="#1b9e77",
        label="Среднее число занятых ремонтников",
    )
    left_axis.set_xlabel("Время, сутки")
    left_axis.set_ylabel("Занятые ремонтники", color="#147a5e")
    left_axis.set_ylim(bottom=0, top=server_count * 1.08)

    right_axis = left_axis.twinx()
    right_axis.plot(
        dynamic.times,
        accepted_rate,
        color="#7570b3",
        label="Принятые заявки в сутки",
    )
    right_axis.plot(
        dynamic.times,
        [parameters.arrival_rate * probability for probability in blocking],
        color="#d95f02",
        linestyle="--",
        label="Отказы в сутки",
    )
    right_axis.set_ylabel("Заявки в сутки")
    lines = left_axis.lines + right_axis.lines
    left_axis.legend(lines, [line.get_label() for line in lines], loc="center right")
    left_axis.set_title("Динамика загрузки и обслуживания")
    return _save_figure(figure, output_directory / "dynamic_metrics.png")


def _plot_stationary_probabilities(
    output_directory: Path, optimization: OptimizationResult
) -> Path:
    result = optimization.optimal.stationary
    states = list(range(len(result.probabilities)))
    figure, axis = plt.subplots(figsize=(8, 4.5))
    sns.barplot(
        x=states,
        y=result.probabilities,
        hue=states,
        palette="Blues",
        legend=False,
        ax=axis,
    )
    axis.set(
        title=f"Стационарные вероятности при {optimization.optimal.server_count} ремонтниках",
        xlabel="Число занятых ремонтников (состояние)",
        ylabel="Вероятность",
    )
    return _save_figure(figure, output_directory / "stationary_probabilities.png")


def _plot_economic_optimization(
    output_directory: Path, optimization: OptimizationResult
) -> Path:
    evaluations = optimization.evaluations
    server_counts = [result.server_count for result in evaluations]
    figure, (profit_axis, cost_axis) = plt.subplots(
        2, 1, figsize=(9, 8), sharex=True, constrained_layout=True
    )

    profit_axis.plot(
        server_counts,
        [result.net_efficiency_per_day for result in evaluations],
        marker="o",
        color="#1b9e77",
        label="Чистая эффективность",
    )
    profit_axis.scatter(
        [optimization.optimal.server_count],
        [optimization.optimal.net_efficiency_per_day],
        color="#d95f02",
        zorder=3,
        label="Оптимум",
    )
    profit_axis.set_ylabel("Рублей в сутки")
    profit_axis.set_title("Экономический выбор числа ремонтников")
    profit_axis.legend()

    cost_axis.plot(
        server_counts,
        [result.operating_cost_per_day for result in evaluations],
        marker=".",
        label="Содержание ремонтников",
    )
    cost_axis.plot(
        server_counts,
        [result.idle_loss_per_day for result in evaluations],
        marker=".",
        label="Потери от простоя",
    )
    cost_axis.plot(
        server_counts,
        [result.rejection_loss_per_day for result in evaluations],
        marker=".",
        label="Потери от отказов",
    )
    cost_axis.set(xlabel="Число ремонтников", ylabel="Рублей в сутки")
    cost_axis.legend()
    return _save_figure(figure, output_directory / "economic_optimization.png")
```

### `report.py`

```python
"""Markdown report generation, including charts and source listings."""

from __future__ import annotations

from pathlib import Path

from lab_2_model.model import (
    DynamicResult,
    ModelParameters,
    OptimizationResult,
    StaffingEvaluation,
    payback_days,
)


def _money(value: float) -> str:
    return f"{value:,.2f}".replace(",", " ")


def _format_table(
    headers: tuple[str, ...], rows: list[tuple[str, ...]]
) -> list[str]:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(row) + " |" for row in rows)
    return lines


def _metrics_row(label: str, values: tuple[float, ...]) -> tuple[str, ...]:
    return (label, *(f"{value:.6f}" for value in values))


def _equations(parameters: ModelParameters) -> list[str]:
    server_count = parameters.initial_servers
    arrival_rate = parameters.arrival_rate
    service_rate = parameters.service_rate
    equations = [
        "Для состояний `S_k` (занято `k` ремонтников) динамическая система:",
        "",
        r"$$\frac{dP_0}{dt}=-\lambda P_0+\mu P_1,$$",
        (
            r"$$\frac{dP_k}{dt}=\lambda P_{k-1}-(\lambda+k\mu)P_k"
            r"+(k+1)\mu P_{k+1},\quad 1\le k<n,$$"
        ),
        r"$$\frac{dP_n}{dt}=\lambda P_{n-1}-n\mu P_n,\qquad P_0(0)=1,\quad P_{k>0}(0)=0.$$",
        "",
        "Для исходного штата подставляем "
        f"`n={server_count}`, `λ={arrival_rate:g} сут⁻¹`, "
        f"`μ={service_rate:g} сут⁻¹`.",
        "",
        "Стационарная система баланса и нормировки:",
        "",
        r"$$\lambda P_0=\mu P_1,$$",
        (
            r"$$\lambda P_{k-1}+ (k+1)\mu P_{k+1}"
            r"=(\lambda+k\mu)P_k,\quad 1\le k<n,$$"
        ),
        r"$$\lambda P_{n-1}=n\mu P_n,\qquad \sum_{k=0}^{n}P_k=1.$$",
        "",
        (
            r"$$P_k=\frac{a^k/k!}{\sum_{j=0}^{n}a^j/j!},\quad "
            r"a=\frac{\lambda}{\mu};\qquad P_{\mathrm{отк}}=P_n.$$"
        ),
        (
            r"$$Q_{\mathrm{отн}}=1-P_n,\quad "
            r"A=\lambda(1-P_n),\quad "
            r"\overline{Z}=\sum_{k=0}^{n}kP_k,\quad "
            r"K_{\mathrm{зан}}=\frac{\overline{Z}}{n}.$$"
        ),
        "",
        "Экономический критерий на одни сутки:",
        "",
        (
            r"$$G_{\mathrm{п}}(n)=q_{\mathrm{э}}n"
            r"+q_{\mathrm{п}}(n-\overline{Z})"
            r"+q_{\mathrm{у}}\lambda P_n,\qquad "
            r"E(n)=q_{\mathrm{об}}A-G_{\mathrm{п}}(n).$$"
        ),
        "",
        (
            "Срок окупаемости увеличения штата: "
            "`T = 40000 · max(0, nопт − 3) / (E(nопт) − E(3))` суток, "
            "если прирост эффективности положителен; иначе мероприятие не окупается."
        ),
        "",
    ]
    return equations


def _economics_rows(
    evaluations: tuple[StaffingEvaluation, ...],
) -> list[tuple[str, ...]]:
    return [
        (
            str(result.server_count),
            f"{result.stationary.blocking_probability:.6f}",
            f"{result.stationary.accepted_rate:.4f}",
            f"{_money(result.revenue_per_day)}",
            f"{_money(result.total_cost_per_day)}",
            f"{_money(result.net_efficiency_per_day)}",
        )
        for result in evaluations
    ]


def write_report(
    output_directory: Path,
    parameters: ModelParameters,
    dynamic: DynamicResult,
    optimization: OptimizationResult,
    plots: dict[str, Path],
) -> Path:
    """Write an editable report with the result tables, plots, and Python sources."""
    output_directory.mkdir(parents=True, exist_ok=True)
    dynamic_final = dynamic.probabilities[-1]
    stationary_baseline = next(
        result
        for result in optimization.evaluations
        if result.server_count == parameters.initial_servers
    )
    optimal = optimization.optimal
    improvement = (
        optimal.net_efficiency_per_day - stationary_baseline.net_efficiency_per_day
    )
    investment = (
        parameters.capital_cost_per_added_server
        * max(0, optimal.server_count - parameters.initial_servers)
    )
    payback = payback_days(stationary_baseline, optimal, parameters)
    dynamic_rows = [
        _metrics_row(f"S{state}", (probability,))
        for state, probability in enumerate(dynamic_final)
    ]
    stationary_rows = [
        _metrics_row(f"S{state}", (probability,))
        for state, probability in enumerate(stationary_baseline.stationary.probabilities)
    ]

    lines = [
        "# Титульный лист",
        "",
        "**Наименование образовательной организации:** ______________________________",
        "",
        "**Кафедра:** _______________________________________________________________",
        "",
        "**Дисциплина:** Теория массового обслуживания",
        "",
        "**Лабораторная работа № 2:** Моделирование системы массового обслуживания",
        "",
        "**Вариант:** 3",
        "",
        "**Выполнил(а), группа:** ___________________________________________________",
        "",
        "**Проверил(а):** ___________________________________________________________",
        "",
        "**Город, год:** ____________________________________________________________",
        "",
        "---",
        "",
        "# Отчет по лабораторной работе",
        "",
        "## 1. Задание и исходные данные",
        "",
        (
            "Исследуется одноканальная по числу поступающих заявок СМО с отказами: "
            "в бригаде работают ремонтники, каждая заявка принимается, если свободен "
            "хотя бы один ремонтник, иначе получает отказ. Требуется исследовать "
            "динамику и стационарный режим, определить экономически оптимальный штат "
            "и срок окупаемости."
        ),
        "",
        *_format_table(
            ("Параметр", "Значение"),
            [
                ("Интенсивность поступления λ", f"{parameters.arrival_rate:g} заявок/сут"),
                ("Интенсивность обслуживания μ", f"{parameters.service_rate:g} заявок/(ремонтник·сут)"),
                ("Доход qоб", f"{_money(parameters.reward_per_request)} руб./заявку"),
                ("Убыток от отказа qу", f"{_money(parameters.rejection_loss_per_request)} руб./заявку"),
                ("Содержание ремонтника qэ", f"{_money(parameters.operating_cost_per_server)} руб./(ремонтник·сут)"),
                ("Потери от простоя qп", f"{_money(parameters.idle_loss_per_server)} руб./(ремонтник·сут)"),
                ("Исходный штат", f"{parameters.initial_servers} ремонтника"),
                ("Капитальные затраты", f"{_money(parameters.capital_cost_per_added_server)} руб./добавленного ремонтника"),
            ],
        ),
        "",
        "## 2. Граф состояний и системы уравнений Эрланга",
        "",
        f"Состояние `S_k` означает занятость `k` из `n={parameters.initial_servers}` ремонтников. "
        "Поступление переводит `S_k → S_(k+1)` с интенсивностью `λ`, "
        "а завершение обслуживания переводит `S_k → S_(k−1)` с интенсивностью `kμ`. "
        "В состоянии `S_n` входящая заявка получает отказ.",
        "",
        f"![Граф состояний исходной системы]({(Path('figures') / plots['state_graph.png'].name).as_posix()})",
        "",
        *_equations(parameters),
        "### Динамические вероятности в конце интервала",
        "",
        f"Численно интегрирована динамическая система из пустого состояния в течение "
        f"{dynamic.times[-1]:g} суток (интервал `{dynamic.times[1] - dynamic.times[0]:.6g}` суток).",
        "",
        *_format_table(
            ("Состояние", f"Pₖ(t), t = {dynamic.times[-1]:g} сут"), dynamic_rows
        ),
        "",
        f"![Динамика вероятностей состояний]({(Path('figures') / plots['dynamic_probabilities.png'].name).as_posix()})",
        "",
        f"![Динамика загрузки и обслуживания]({(Path('figures') / plots['dynamic_metrics.png'].name).as_posix()})",
        "",
        "### Стационарные характеристики исходного штата",
        "",
        *_format_table(("Состояние", "Стационарная Pₖ"), stationary_rows),
        "",
        *_format_table(
            ("Показатель", "Значение"),
            [
                ("Вероятность отказа", f"{stationary_baseline.stationary.blocking_probability:.6f}"),
                ("Относительная пропускная способность", f"{stationary_baseline.stationary.relative_throughput:.6f}"),
                ("Абсолютная пропускная способность, заявок/сут", f"{stationary_baseline.stationary.accepted_rate:.4f}"),
                ("Среднее число занятых ремонтников", f"{stationary_baseline.stationary.mean_busy_servers:.4f}"),
                ("Коэффициент занятости ремонтника", f"{stationary_baseline.stationary.utilization:.6f}"),
                ("Среднее число простаивающих ремонтников", f"{stationary_baseline.stationary.mean_idle_servers:.4f}"),
            ],
        ),
        "",
        f"![Стационарные вероятности состояний]({(Path('figures') / plots['stationary_probabilities.png'].name).as_posix()})",
        "",
        "## 3. Экономическое сравнение и оптимальный штат",
        "",
        *_format_table(
            (
                "Ремонтники",
                "Отказ Pₙ",
                "Принято, заявок/сут",
                "Доход, руб./сут",
                "Расходы и потери, руб./сут",
                "Эффективность E, руб./сут",
            ),
            _economics_rows(optimization.evaluations),
        ),
        "",
        f"![Экономические показатели по числу ремонтников]({(Path('figures') / plots['economic_optimization.png'].name).as_posix()})",
        "",
        "## 4. Вывод",
        "",
        (
            f"Максимальная стационарная чистая эффективность достигается при "
            f"**{optimal.server_count} ремонтниках**: "
            f"{_money(optimal.net_efficiency_per_day)} руб./сут против "
            f"{_money(stationary_baseline.net_efficiency_per_day)} руб./сут "
            f"при исходном штате из {parameters.initial_servers} человек. "
            f"Прирост составляет {_money(improvement)} руб./сут."
        ),
        "",
        f"Капитальные вложения для перехода к оптимальному штату: {_money(investment)} руб.",
        (
            f"Срок окупаемости: **{payback:.2f} суток**."
            if payback is not None
            else "Переход к оптимальному штату не окупается относительно исходного варианта."
        ),
        "",
        "## Приложение. Листинги файлов программной среды",
        "",
        "Исходные файлы, использованные для расчета и построения графиков:",
        "",
    ]

    package_directory = Path(__file__).parent
    for filename in ("__init__.py", "model.py", "plots.py", "report.py", "cli.py"):
        source = (package_directory / filename).read_text(encoding="utf-8")
        lines.extend(
            [
                f"### `{filename}`",
                "",
                "```python",
                source.rstrip(),
                "```",
                "",
            ]
        )

    report_path = output_directory / "report.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path
```

### `cli.py`

```python
"""Command-line entry point for calculations and report generation."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from lab_2_model.model import (
    DEFAULT_PARAMETERS,
    dynamic_probabilities,
    optimize_staffing,
    payback_days,
)
from lab_2_model.plots import create_plots
from lab_2_model.report import write_report


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Расчет СМО с отказами и формирование отчета по варианту 3."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("results"),
        help="каталог для отчета и графиков (по умолчанию: results)",
    )
    parser.add_argument(
        "--duration-days",
        type=float,
        default=1.0,
        help="интервал динамического расчета в сутках (по умолчанию: 1)",
    )
    parser.add_argument(
        "--time-step",
        type=float,
        default=0.01,
        help="максимальный шаг интегрирования в сутках (по умолчанию: 0.01)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _build_parser().parse_args(argv)
    parameters = DEFAULT_PARAMETERS
    dynamic = dynamic_probabilities(
        parameters.initial_servers,
        parameters,
        duration_days=arguments.duration_days,
        time_step_days=arguments.time_step,
    )
    optimization = optimize_staffing(parameters)
    figures_directory = arguments.output_dir / "figures"
    plots = create_plots(figures_directory, parameters, dynamic, optimization)
    report_path = write_report(
        arguments.output_dir, parameters, dynamic, optimization, plots
    )

    baseline = next(
        result
        for result in optimization.evaluations
        if result.server_count == parameters.initial_servers
    )
    improvement = (
        optimization.optimal.net_efficiency_per_day - baseline.net_efficiency_per_day
    )
    payback = payback_days(baseline, optimization.optimal, parameters)

    print(f"Оптимальное число ремонтников: {optimization.optimal.server_count}")
    print(f"Чистая эффективность: {optimization.optimal.net_efficiency_per_day:.2f} руб./сут")
    print(f"Прирост к исходному штату: {improvement:.2f} руб./сут")
    if payback is None:
        print("Окупаемость не достигается.")
    else:
        print(f"Срок окупаемости: {payback:.2f} суток")
    print(f"Отчет и графики сохранены: {report_path.resolve()}")
    return 0
```
