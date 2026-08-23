from lmnr import evaluate

from app.core.config import get_settings
from app.evals.evaluators import (
    context_recall_score,
    conversation_continuation_score,
    expected_any_score,
    expected_contains_score,
    forbidden_contains_score,
    multi_turn_negative_score,
    non_empty_score,
)
from app.evals.executors import multi_turn_response_executor
from app.evals.loaders import load_multi_turn_datapoints


def main() -> None:
    settings = get_settings()

    evaluate(
        data=load_multi_turn_datapoints(),
        executor=multi_turn_response_executor,
        evaluators={
            "expected_contains": expected_contains_score,
            "forbidden_contains": forbidden_contains_score,
            "non_empty": non_empty_score,
            "context_recall": context_recall_score,
            "conversation_continuation": conversation_continuation_score,
            "multi_turn_negative": multi_turn_negative_score,
            "expected_any": expected_any_score,
        },
        name="Multi-turn response",
        group_name="multi-turn-response",
        project_api_key=settings.lmnr_project_api_key,
        base_url=settings.lmnr_base_url,
        http_port=settings.lmnr_http_port,
        grpc_port=settings.lmnr_grpc_port,
        concurrency_limit=1,
    )


if __name__ == "__main__":
    main()
