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
