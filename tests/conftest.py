"""Shared fixtures and helpers for the test suite."""

import pytest

from src.logger.logger import Logger


class NullLogger(Logger):
    """A no-op logger used in tests to suppress all output."""

    def log_header(
        self,
        section_name: str,
        equation1: object,
        equation2: object,
    ) -> None:
        _ = section_name, equation1, equation2

    def log_method_header(
        self,
        method_name: str,
        variable: str,
        equation1: object,
        equation2: object,
    ) -> None:
        _ = method_name, variable, equation1, equation2

    def log_result(self, math_term: object) -> None:
        _ = math_term

    def enter_section(self, section_name: str, level: int, label: str = "") -> None:
        _ = section_name, level, label

    def exit_section(self, section: object) -> None:
        _ = section

    def enter_itemize(self) -> None:
        return None

    def exit_itemize(self) -> None:
        return None

    def add_item(self, text: str, *values: object) -> None:
        _ = text, values

    def info(self, text: str, *values: object, first_of_row: bool = False) -> None:
        _ = text, values, first_of_row

    def show_math(self, math_term: object, end_text: str = "\n") -> None:
        _ = math_term, end_text

    def log_solution(
        self,
        variable: str,
        solution1: object,
        other_variable: str,
        solution2: object,
    ) -> None:
        _ = variable, solution1, other_variable, solution2

    def label_section(self, section: object, label: str) -> None:
        _ = section, label

    def get_section_ref(self, label: str) -> str:
        return label


@pytest.fixture
def null_logger() -> NullLogger:
    return NullLogger()
