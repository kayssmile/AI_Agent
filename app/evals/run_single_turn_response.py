"""Run single-turn response evaluations with Laminar."""

from lmnr import evaluate

from app.core.config import settings
from app.evals.evaluators import (
    expected_contains_score,
    golden_expected_score,
    secondary_overlap_score,
    forbidden_contains_score,
    non_empty_score,
    negative_expected_score,
)
from app.evals.executors import response_executor
from app.evals.loaders import load_response_datapoints


def main() -> None:
    """Run single-turn response evals and send scores to Laminar."""
    result = evaluate(
        data=load_response_datapoints(),
        executor=response_executor,
        evaluators={
            "expected_contains": expected_contains_score,
            "forbidden_contains": forbidden_contains_score,
            "non_empty": non_empty_score,
            "golden_expected": golden_expected_score,
            "secondary_overlap": secondary_overlap_score,
            "negative_expected": negative_expected_score,
        },
        name="Single-turn response",
        group_name="single-turn-response",
        project_api_key=settings.lmnr_project_api_key,
        base_url=settings.lmnr_base_url,
        http_port=settings.lmnr_http_port,
        grpc_port=settings.lmnr_grpc_port,
        concurrency_limit=1,
    )

    if result:
        print(result)


if __name__ == "__main__":
    main()
