from __future__ import annotations

import math
import tempfile
import unittest
from pathlib import Path

from lab_2_model.cli import main
from lab_2_model.model import (
    DEFAULT_PARAMETERS,
    ModelParameters,
    dynamic_probabilities,
    evaluate_staffing,
    optimize_staffing,
    payback_days,
    stationary_metrics,
    stationary_probabilities,
)


class StationaryModelTests(unittest.TestCase):
    def test_probabilities_are_normalized_and_satisfy_local_balance(self) -> None:
        parameters = DEFAULT_PARAMETERS
        probabilities = stationary_probabilities(3, parameters)
        offered_load = parameters.arrival_rate / parameters.service_rate

        self.assertAlmostEqual(math.fsum(probabilities), 1.0, places=14)
        for state in range(1, 4):
            self.assertAlmostEqual(
                probabilities[state] / probabilities[state - 1],
                offered_load / state,
                places=13,
            )

    def test_throughput_matches_mean_service_completion_rate(self) -> None:
        metrics = stationary_metrics(3)

        self.assertAlmostEqual(
            metrics.accepted_rate,
            DEFAULT_PARAMETERS.service_rate * metrics.mean_busy_servers,
            places=12,
        )
        self.assertAlmostEqual(
            metrics.utilization * 3 + metrics.mean_idle_servers,
            3,
            places=12,
        )

    def test_transient_probabilities_converge_to_stationary_distribution(self) -> None:
        transient = dynamic_probabilities(3, duration_days=8.0, time_step_days=0.02)
        stationary = stationary_probabilities(3)

        self.assertAlmostEqual(math.fsum(transient.probabilities[-1]), 1.0, places=12)
        for actual, expected in zip(
            transient.probabilities[-1], stationary, strict=True
        ):
            self.assertAlmostEqual(actual, expected, delta=1e-7)


class EconomicModelTests(unittest.TestCase):
    def test_optimum_and_payback_match_variant_three(self) -> None:
        optimization = optimize_staffing()
        baseline = evaluate_staffing(3)
        daily_improvement = (
            optimization.optimal.net_efficiency_per_day
            - baseline.net_efficiency_per_day
        )

        self.assertEqual(optimization.optimal.server_count, 7)
        self.assertAlmostEqual(
            optimization.optimal.net_efficiency_per_day,
            1225.3016286606403,
            places=9,
        )
        self.assertAlmostEqual(
            payback_days(baseline, optimization.optimal),
            4 * 40_000 / daily_improvement,
            places=10,
        )

    def test_optimization_keeps_baseline_available_for_comparison(self) -> None:
        parameters = ModelParameters(
            reward_per_request=0,
            operating_cost_per_server=1_000,
        )

        optimization = optimize_staffing(parameters)
        self.assertEqual(optimization.optimal.server_count, 1)
        self.assertIn(3, {item.server_count for item in optimization.evaluations})
        baseline = next(
            item for item in optimization.evaluations if item.server_count == 3
        )
        self.assertEqual(payback_days(baseline, optimization.optimal, parameters), 0)
        self.assertIsNone(payback_days(baseline, baseline, parameters))


class ReportIntegrationTests(unittest.TestCase):
    def test_cli_writes_report_and_every_figure(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_directory = Path(temporary_directory)

            exit_code = main(["--output-dir", str(output_directory)])

            self.assertEqual(exit_code, 0)
            report_path = output_directory / "report.md"
            report = report_path.read_text(encoding="utf-8")
            self.assertIn("# Титульный лист", report)
            self.assertIn(r"\frac{dP_1}{dt}=8P_{0}-10.3P_1+4.6P_{2}", report)
            self.assertIn(r"P_0=\frac{1}{1.000000000+3.478260870", report)
            self.assertIn("Проверка нормировки", report)
            self.assertIn("Z̄ = 1·0.198294 + 2·0.344859 + 3·0.399837", report)
            self.assertIn("Gп = 30·3", report)
            self.assertIn("## Приложение. Листинги", report)
            self.assertIn("Максимальная стационарная чистая эффективность", report)

            figures = output_directory / "figures"
            expected_figures = {
                "state_graph.png",
                "dynamic_probabilities.png",
                "dynamic_metrics.png",
                "stationary_probabilities.png",
                "economic_optimization.png",
            }
            self.assertEqual(
                {path.name for path in figures.glob("*.png")}, expected_figures
            )
            for figure in figures.glob("*.png"):
                self.assertGreater(figure.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
