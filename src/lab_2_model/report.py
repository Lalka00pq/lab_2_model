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
