"""Shared fixtures and helpers for the test suite."""

import pytest

from src.logger.logger import Logger


class NullLogger(Logger):
    """A no-op logger used in tests to suppress all output."""

    def log_header(self, section_name, equation1, equation2):
        return None

    def log_method_header(self, method_name, variable, equation1, equation2):
        return None

    def log_result(self, math_term):
        pass

    def enter_section(self, section_name, level, label=""):
        return None

    def exit_section(self, section):
        pass

    def enter_itemize(self):
        pass

    def exit_itemize(self):
        pass

    def add_item(self, text, *values):
        pass

    def info(self, text, *values, first_of_row=False):
        pass

    def show_math(self, math_term, end_text="\n"):
        pass

    def log_solution(self, variable, solution1, other_variable, solution2):
        pass

    def label_section(self, section, label):
        pass

    def get_section_ref(self, label):
        return label

@pytest.fixture
def null_logger():
    return NullLogger()
