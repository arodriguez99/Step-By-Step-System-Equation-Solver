import pytest

from src.logger.latex_logger import LatexLogger
from tests.log_test_utils import RUNNERS, assert_matches_snapshot


@pytest.mark.parametrize(
    "snapshot_name",
    [
        "substitution",
        "equalization",
        "reduction",
        "check_solution_ok",
        "check_solution_fail",
        "full_pipeline",
    ],
)
def test_latex_logs_match_snapshot(snapshot_name: str) -> None:
    logger = LatexLogger()

    RUNNERS[snapshot_name](logger)

    assert_matches_snapshot(
        actual=logger.doc.dumps(),
        backend="latex",
        snapshot_name=snapshot_name,
        extension="tex",
    )
