"""Markdown report generation, including charts and source listings."""

from __future__ import annotations

from math import factorial, fsum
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


def _equations(
    parameters: ModelParameters,
    probabilities: tuple[float, ...],
) -> list[str]:
    server_count = parameters.initial_servers
    arrival_rate = parameters.arrival_rate
    service_rate = parameters.service_rate

    def format_rate(value: float) -> str:
        return f"{value:g}"

    dynamic_equations = [
        rf"$$\frac{{dP_0}}{{dt}}=-{format_rate(arrival_rate)}P_0"
        rf"+{format_rate(service_rate)}P_1,$$"
    ]
    for state in range(1, server_count):
        leaving_rate = arrival_rate + state * service_rate
        next_service_rate = (state + 1) * service_rate
        dynamic_equations.append(
            rf"$$\frac{{dP_{state}}}{{dt}}={format_rate(arrival_rate)}P_{{{state - 1}}}"
            rf"-{format_rate(leaving_rate)}P_{state}"
            rf"+{format_rate(next_service_rate)}P_{{{state + 1}}},$$"
        )
    dynamic_equations.append(
        rf"$$\frac{{dP_{server_count}}}{{dt}}="
        rf"{format_rate(arrival_rate)}P_{{{server_count - 1}}}"
        rf"-{format_rate(server_count * service_rate)}P_{server_count},$$"
    )

    stationary_equations = [
        rf"$$ {format_rate(arrival_rate)}P_0={format_rate(service_rate)}P_1,$$"
    ]
    for state in range(1, server_count):
        next_service_rate = (state + 1) * service_rate
        leaving_rate = arrival_rate + state * service_rate
        stationary_equations.append(
            rf"$$ {format_rate(arrival_rate)}P_{{{state - 1}}}"
            rf"+{format_rate(next_service_rate)}P_{{{state + 1}}}"
            rf"={format_rate(leaving_rate)}P_{state},$$"
        )
    stationary_equations.extend(
        [
            rf"$$ {format_rate(arrival_rate)}P_{{{server_count - 1}}}"
            rf"={format_rate(server_count * service_rate)}P_{server_count},$$",
            r"$$\sum_{k=0}^{n}P_k=1.$$",
        ]
    )

    offered_load = arrival_rate / service_rate
    erlang_weights = tuple(
        offered_load**state / factorial(state) for state in range(server_count + 1)
    )
    normalizer = fsum(erlang_weights)
    weight_terms = "+".join(f"{weight:.9f}" for weight in erlang_weights)
    p0_calculation = (
        rf"$$a=\frac{{{format_rate(arrival_rate)}}}{{{format_rate(service_rate)}}}"
        rf"={offered_load:.9f},\qquad "
        rf"P_0=\frac{{1}}{{{weight_terms}}}"
        rf"=\frac{{1}}{{{normalizer:.9f}}}={probabilities[0]:.9f}.$$"
    )
    probability_calculations = []
    for state in range(1, server_count + 1):
        probability_calculations.append(
            rf"$$P_{state}="
            rf"\frac{{{offered_load:.9f}^{state}}}{{{state}!}}"
            rf"\cdot {probabilities[0]:.9f}={probabilities[state]:.9f}.$$"
        )
    initial_zero_probabilities = "=".join(
        f"P_{state}(0)" for state in range(1, server_count + 1)
    )
    normalization_sum = "+".join(
        f"P_{state}" for state in range(server_count + 1)
    )
    occupancy_terms = " + ".join(
        f"{state}·{probabilities[state]:.6f}"
        for state in range(1, server_count + 1)
    )
    blocking_probability = probabilities[-1]
    relative_throughput = 1.0 - blocking_probability
    accepted_rate = arrival_rate * relative_throughput
    mean_busy_servers = fsum(
        state * probability for state, probability in enumerate(probabilities)
    )
    mean_idle_servers = server_count - mean_busy_servers
    utilization = mean_busy_servers / server_count
    revenue = parameters.reward_per_request * accepted_rate
    operating_cost = parameters.operating_cost_per_server * server_count
    idle_loss = parameters.idle_loss_per_server * mean_idle_servers
    rejection_loss = (
        parameters.rejection_loss_per_request * arrival_rate * blocking_probability
    )
    total_cost = operating_cost + idle_loss + rejection_loss
    net_efficiency = revenue - total_cost

    equations = [
        (
            "Для состояний `S_k` (занято `k` ремонтников) подставляем "
            f"`λ={format_rate(arrival_rate)} сут⁻¹`, "
            f"`μ={format_rate(service_rate)} сут⁻¹` "
            f"и `n={server_count}`. Получаем динамическую систему:"
        ),
        "",
        *dynamic_equations,
        "",
        rf"$$P_0(0)=1,\qquad {initial_zero_probabilities}=0.$$",
        "",
        (
            "В стационарном режиме производные равны нулю. Подстановка тех же "
            "интенсивностей в уравнения баланса даёт:"
        ),
        "",
        *stationary_equations,
        "",
        "Численное решение стационарной системы по формуле Эрланга:",
        "",
        r"$$P_k=\frac{a^k/k!}{\sum_{j=0}^{n}a^j/j!},\qquad "
        r"a=\frac{\lambda}{\mu},\qquad P_{\mathrm{отк}}=P_n.$$",
        "",
        p0_calculation,
        *probability_calculations,
        (
            "Проверка нормировки: "
            + " + ".join(f"{probability:.9f}" for probability in probabilities)
            + " = "
            + f"{sum(probabilities):.9f} ≈ 1."
        ),
        "",
        (
            r"$$Q_{\mathrm{отн}}=1-P_n,\quad "
            r"A=\lambda(1-P_n),\quad "
            r"\overline{Z}=\sum_{k=0}^{n}kP_k,\quad "
            r"K_{\mathrm{зан}}=\frac{\overline{Z}}{n}.$$"
        ),
        (
            f"Подставляем найденные вероятности для исходных "
            f"{server_count} ремонтников: "
            f"`Qотн = 1 − {blocking_probability:.6f} = {relative_throughput:.6f}`; "
            f"`A = {arrival_rate:g} · {relative_throughput:.6f} "
            f"= {accepted_rate:.6f} заявок/сут`; "
            f"`Z̄ = {occupancy_terms} = {mean_busy_servers:.6f}`; "
            f"`Kзан = {mean_busy_servers:.6f}/{server_count} = {utilization:.6f}`; "
            f"`число простаивающих = {server_count} − {mean_busy_servers:.6f} "
            f"= {mean_idle_servers:.6f}`."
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
            f"Для исходного штата (`n={server_count}`) численная подстановка даёт: "
            f"`Gп = {parameters.operating_cost_per_server:g}·{server_count} "
            f"+ {parameters.idle_loss_per_server:g}·({server_count} − {mean_busy_servers:.6f}) "
            f"+ {parameters.rejection_loss_per_request:g}·{arrival_rate:g}·"
            f"{blocking_probability:.6f} = {total_cost:.6f} руб./сут`; "
            f"`E = {parameters.reward_per_request:g}·{accepted_rate:.6f} "
            f"− {total_cost:.6f} "
            f"= {net_efficiency:.6f} руб./сут`."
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
        *_equations(parameters, stationary_baseline.stationary.probabilities),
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
