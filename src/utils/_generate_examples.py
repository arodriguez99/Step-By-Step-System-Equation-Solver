"""Generate all example equation systems with both PDF and terminal outputs."""

import logging
import shutil
import subprocess
import sys
from pathlib import Path

# Define 10 complex, unsimplified systems with fractions and constants on both sides.
EXAMPLES = [
    ("example1", "3/2x-2y+x=15", "2y+5=8+2x"),
    ("example2", "5+2/3x=7y-3x", "y+4/5x=3y+5"),
    ("example3", "2x+3/2y-x=7", "5x-1/3y=2x+15"),
    ("example4", "6-2/4x+y=4y+1", "2/5y-1=5x-3y+8"),
    ("example5", "4/3x-2y+3x=20", "2x-3/7x-y=-1"),
    ("example6", "9/2-2x+y=3x+2", "2y-8/3=4x-y+1"),
    ("example7", "1/2x+x-5y=-6", "7y+2/4x-3y=9"),
    ("example8", "3+4/3y-x=2y+7", "6y-2/5x=3x-y+4"),
    ("example9", "2/3x+3y-x+y=11", "5/2-2y+3x=x+1"),
    ("example10", "2y+1/4x-4x=7", "2y-3/2x=8+x"),
]

PROJECT_ROOT = Path(__file__).parent
EXAMPLES_DIR = PROJECT_ROOT / "examples"
LOGGER = logging.getLogger(__name__)


def _run_main(eq1: str, eq2: str, output: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603
        [sys.executable, "-m", "src.main", eq1, eq2, "-o", output],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    for example_name, eq1, eq2 in EXAMPLES:
        example_dir = EXAMPLES_DIR / example_name
        example_dir.mkdir(parents=True, exist_ok=True)
        LOGGER.info("\n%s", "=" * 60)
        LOGGER.info("Generating %s...", example_name)
        LOGGER.info("  Equations: %s | %s", eq1, eq2)
        LOGGER.info("%s", "=" * 60)

        LOGGER.info("  -> Generating terminal output...")
        cmd_output = _run_main(eq1, eq2, "cmd")
        if cmd_output.returncode != 0:
            LOGGER.error("  X Error: %s", cmd_output.stderr)
            continue

        # Terminal-mode logs are written to stderr by src.main.
        log_file = example_dir / "solution.log"
        output_text = cmd_output.stderr or cmd_output.stdout
        log_file.write_text(output_text)
        LOGGER.info("  OK Saved: %s", log_file.name)

        LOGGER.info("  -> Generating PDF...")
        pdf_output = _run_main(eq1, eq2, "pdf")
        if pdf_output.returncode != 0:
            LOGGER.error("  X Error: %s", pdf_output.stderr)
            continue

        result_pdf = PROJECT_ROOT / "result.pdf"
        if result_pdf.exists():
            dest_pdf = example_dir / "solution.pdf"
            shutil.move(str(result_pdf), str(dest_pdf))
            LOGGER.info("  OK Saved: %s", dest_pdf.name)
        else:
            LOGGER.error("  X PDF not found at %s", result_pdf)

    LOGGER.info("\n%s", "=" * 60)
    LOGGER.info("OK All examples generated successfully!")
    LOGGER.info("%s\n", "=" * 60)


if __name__ == "__main__":
    main()
