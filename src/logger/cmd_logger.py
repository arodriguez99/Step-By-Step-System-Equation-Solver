import logging
import re
from typing import TextIO

from src.logger.logger import Logger


class CmdLogger(Logger):
    @staticmethod
    def _normalize_latex_text(text: str) -> str:
        normalized = re.sub(r"\\cdot", "·", text)
        normalized = re.sub(r"\\Rightarrow", " ⇒ ", normalized)
        normalized = re.sub(r"\\text", "", normalized)
        normalized = re.sub(r"{", "", normalized)
        normalized = re.sub(r"}", "", normalized)
        normalized = re.sub(r"\\cmark", "✓", normalized)
        return re.sub(r"\\xmark", "✗", normalized)

    def __init__(self, stream: TextIO | None = None) -> None:
        super().__init__()
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        root_logger.handlers.clear()
        handler = logging.StreamHandler(stream)
        handler.setFormatter(logging.Formatter("%(message)s"))
        handler.terminator = ""
        root_logger.addHandler(handler)
        self.logger = logging.getLogger(__name__)
        self.level = [0]

    def log_header(
        self,
        section_name: str,
        equation1: object,
        equation2: object,
    ) -> None:
        self.logger.info("%s\n", section_name)
        if equation1 is not None and equation2 is not None:
            self.logger.info("Equación 1.) %s\n", equation1)
            self.logger.info("Equación 2.) %s\n", equation2)
        self.level = [0]

    def log_result(self, math_term: object, end_text: str = "\n") -> None:
        math_term_str = str(
            "".join(str(part) for part in math_term) if isinstance(math_term, list) else math_term
        )
        math_term_str = CmdLogger._normalize_latex_text(str(math_term_str))
        math_term_to_show = " " * (self.level[-1] + 2) + math_term_str + end_text
        self.logger.info(math_term_to_show)

    def log_solution(
        self,
        variable: str,
        solution1: object,
        other_variable: str,
        solution2: object,
    ) -> None:
        self.logger.info("  %s = %s & %s = %s\n\n", variable, solution1, other_variable, solution2)

    def log_no_solutions(self, equation: object) -> None:
        subsection = self.enter_section("No hay solución!", 2)
        self.info(
            "Como hemos llegado a un punto donde los dos lados de la equación son diferentes:\n",
            first_of_row=True,
        )
        self.log_result(equation)
        self.info(
            "Podemos concluir que el sistema de equaciones no tiene ninguna solución!\n\n",
            first_of_row=True,
        )
        self.exit_section(subsection)
        self.exit_section(subsection)

    def log_inf_solutions(self, equation: object) -> None:
        subsection = self.enter_section("Hay infinitas soluciones!", 2)
        self.info(
            "Como hemos llegado a un punto donde los dos lados de la equación son iguales:\n",
            first_of_row=True,
        )
        self.log_result(equation)
        self.info(
            "Podemos concluir que el sistema de equaciones tiene infinitas soluciones!\n\n",
            first_of_row=True,
        )
        self.exit_section(subsection)
        self.exit_section(subsection)

    def enter_section(self, section_name: str, level: int, label: str = "") -> object | None:  # noqa: ARG002
        self.info(" " * self.level[-1] + "\n%s\n", section_name)
        self.level.append(level)
        return None

    def exit_section(self, section: object) -> None:  # noqa: ARG002
        self.level.pop(-1)

    def enter_itemize(self) -> None:
        self.level.append(self.level[-1] + 2)
        self.logger.info("\n")

    def exit_itemize(self) -> None:
        self.level.pop(-1)

    def info(self, text: str, *values: object, first_of_row: bool = False) -> None:
        text_to_show = (" " * self.level[-1] if first_of_row else "") + text
        if values:
            self.logger.info(text_to_show, *values)
            return
        self.logger.info(text_to_show)

    def show_math(self, math_term: object, end_text: str = "\n") -> None:
        math_term_str = (
            "".join(str(part) for part in math_term) if isinstance(math_term, list) else math_term
        )
        math_term_str = CmdLogger._normalize_latex_text(str(math_term_str))
        self.logger.info("%s%s", math_term_str, end_text)

    def add_item(self, text: str, *values: object) -> None:
        text_to_show = " " * self.level[-1] + text + "\n"
        if values:
            self.logger.info(text_to_show, *values)
            return
        self.logger.info(text_to_show)

    def label_section(self, section: object, label: str) -> None:
        pass

    def get_section_ref(self, label: str) -> str:  # noqa: ARG002
        return ""
