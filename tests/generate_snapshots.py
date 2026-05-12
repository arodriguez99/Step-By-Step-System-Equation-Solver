"""Regenerate log snapshots for cmd and LaTeX logger tests."""

import io
import logging
from pathlib import Path

from src.logger.cmd_logger import CmdLogger
from src.logger.latex_logger import LatexLogger
from tests.log_test_utils import RUNNERS

LOGGER = logging.getLogger(__name__)


def _has_xmark(text: str) -> bool:
    return "\\xmark" in text or "✗" in text


def _validate_snapshot_output(snapshot_name: str, text: str, backend: str) -> None:
    has_xmark = _has_xmark(text) if backend == "cmd" else "\\text{ \\xmark}" in text
    if snapshot_name == "check_solution_fail":
        if not has_xmark:
            msg = f"{snapshot_name} in {backend} output should contain xmark"
            raise ValueError(msg)
        return
    if has_xmark:
        msg = f"{snapshot_name} in {backend} output produced an unexpected xmark"
        raise ValueError(msg)


def regenerate_snapshots() -> None:
    project_root = Path(__file__).resolve().parents[1]
    snapshots_root = project_root / "tests" / "snapshots"
    cmd_root = snapshots_root / "cmd"
    latex_root = snapshots_root / "latex"

    cmd_root.mkdir(parents=True, exist_ok=True)
    latex_root.mkdir(parents=True, exist_ok=True)

    for snapshot_name, runner in RUNNERS.items():
        stream = io.StringIO()
        cmd_logger = CmdLogger(stream=stream)
        runner(cmd_logger)
        cmd_text = stream.getvalue()
        _validate_snapshot_output(snapshot_name, cmd_text, "cmd")
        cmd_path = cmd_root / f"{snapshot_name}.txt"
        cmd_path.write_text(cmd_text, encoding="utf-8")
        LOGGER.info("Updated %s", cmd_path.relative_to(project_root))

    for snapshot_name, runner in RUNNERS.items():
        latex_logger = LatexLogger()
        runner(latex_logger)
        latex_text = latex_logger.doc.dumps()
        _validate_snapshot_output(snapshot_name, latex_text, "latex")
        latex_path = latex_root / f"{snapshot_name}.tex"
        latex_path.write_text(latex_text, encoding="utf-8")
        LOGGER.info("Updated %s", latex_path.relative_to(project_root))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    regenerate_snapshots()
    LOGGER.info("Snapshot regeneration completed.")


if __name__ == "__main__":
    main()
