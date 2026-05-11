import io

import pytest

from src.logger.cmd_logger import CmdLogger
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
def test_cmd_logs_match_snapshot(snapshot_name: str) -> None:
    stream = io.StringIO()
    logger = CmdLogger(stream=stream)

    RUNNERS[snapshot_name](logger)

    assert_matches_snapshot(
        actual=stream.getvalue(),
        backend="cmd",
        snapshot_name=snapshot_name,
        extension="txt",
    )
