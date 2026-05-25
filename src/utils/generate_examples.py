"""Generate all example equation systems with both PDF and terminal outputs."""

import logging
import shutil
import subprocess
import sys
from pathlib import Path

# Define 15 systems total, including unique-solution, no-solution, and infinite-solution cases.
# Each tuple: (name, eq1, eq2, lang) — alternating en/es to showcase both languages.
EXAMPLES = [
    ("example01", "3/2*x-2y+x=15", "2y+5=8+2x", "en"),
    ("example02", "5+x2/3=7y-3x", "y+4/5*x=3y+5", "es"),
    ("example03", "2x+3y/2-x=7", "5x-y/3=2x+15", "en"),
    ("example04", "4/3*x-2*y+3x=20", "2x-3x/7-y=-1", "es"),
    ("example05", "9/2-2x+y=3x+2", "2y-8/3=4x-y+1", "en"),
    ("example06", "x*1/2+x-5y=-6", "7y+2/4*x-3y=9", "es"),
    ("example07", "3+4/3*y-x=2y+7", "6y-x*2/5=3x-y+4", "en"),
    ("example08", "2y+x/4-4x=7", "2y-x*3/2=8+x", "es"),
    ("example09", "x+y=2", "x+y=5", "en"),
    ("example10", "2x-3/2*y+4=5x-y", "4x-3y+8=10x-2y+1", "es"),
    ("example11", "x+y=2", "2x+2y=4", "en"),
    ("example12", "x*3/2-2y+5=1x/2-y+7", "4x-4y+1=2x-2y+5", "es"),
    ("example13", "(3x+6)/9+y=8", "2*(x-y)=4", "en"),
    ("example14", "4*(x+2)-2y=10", "(6y-3x)/2=5", "es"),
    ("example15", "(9-3y)/8+2x=7", "3*(y-2)+x=4", "en"),
]

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXAMPLES_DIR = PROJECT_ROOT / "examples"
LOGGER = logging.getLogger(__name__)


def _run_main(
    eq1: str, eq2: str, output: str, lang: str = "es"
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603
        [sys.executable, "-m", "src.main", eq1, eq2, "-o", output, "-l", lang],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def _has_invalid_marker(text: str) -> bool:
    return "✗" in text or r"\xmark" in text


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    failed_examples: list[str] = []

    for example_name, eq1, eq2, lang in EXAMPLES:
        example_dir = EXAMPLES_DIR / example_name
        example_dir.mkdir(parents=True, exist_ok=True)
        LOGGER.info("\n%s", "=" * 60)
        LOGGER.info("Generating %s... [%s]", example_name, lang)
        LOGGER.info("  Equations: %s | %s", eq1, eq2)
        LOGGER.info("%s", "=" * 60)

        LOGGER.info("  -> Generating terminal output...")
        cmd_output = _run_main(eq1, eq2, "cmd", lang)
        if cmd_output.returncode != 0:
            LOGGER.error("  X Error: %s", cmd_output.stderr)
            failed_examples.append(example_name)
            continue

        # Terminal-mode logs are written to stderr by src.main.
        output_text = cmd_output.stderr or cmd_output.stdout
        if _has_invalid_marker(output_text):
            LOGGER.error("  X Error: found invalid check marker (xmark) in terminal output")
            failed_examples.append(example_name)
            continue

        log_file = example_dir / "solution.log"
        log_file.write_text(output_text)
        LOGGER.info("  OK Saved: %s", log_file.name)

        LOGGER.info("  -> Generating PDF...")
        pdf_output = _run_main(eq1, eq2, "pdf", lang)
        if pdf_output.returncode != 0:
            LOGGER.error("  X Error: %s", pdf_output.stderr)
            failed_examples.append(example_name)
            continue

        result_pdf = PROJECT_ROOT / "result.pdf"
        if result_pdf.exists():
            dest_pdf = example_dir / "solution.pdf"
            shutil.move(str(result_pdf), str(dest_pdf))
            LOGGER.info("  OK Saved: %s", dest_pdf.name)
        else:
            LOGGER.error("  X PDF not found at %s", result_pdf)
            failed_examples.append(example_name)

    if failed_examples:
        LOGGER.error("\n%s", "=" * 60)
        LOGGER.error("X Failed examples: %s", ", ".join(failed_examples))
        LOGGER.error("%s\n", "=" * 60)
        msg = "Example generation failed for one or more systems"
        raise RuntimeError(msg)

    LOGGER.info("\n%s", "=" * 60)
    LOGGER.info("OK All examples generated successfully!")
    LOGGER.info("%s\n", "=" * 60)


if __name__ == "__main__":
    main()
