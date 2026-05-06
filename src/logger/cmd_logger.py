import logging
import re

from src.logger.logger import Logger


class CmdLogger(Logger):
    def __init__(self) -> None:
        super().__init__()
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        root_logger.handlers.clear()
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        handler.terminator = ""
        root_logger.addHandler(handler)
        self.logger = logging.getLogger(__name__)
        self.level = [0]

    def log_method_header(
        self,
        method_name: str,
        variable: str,
        equation1: object,
        equation2: object,
    ) -> None:
        self.logger.info("\n### Método de %s sobre %s ###\n", method_name, variable)
        self.logger.info("Equación 1.) %s\n", equation1)
        self.logger.info("Equación 2.) %s\n", equation2)
        self.level = [0]

    def log_result(self, math_term: object) -> None:
        math_term_str = str(
            "".join(str(part) for part in math_term) if isinstance(math_term, list) else math_term
        )
        math_term_str = re.sub(r"\\cdot", "·", str(math_term_str))
        math_term_str = re.sub(r"\\Rightarrow", " ⇒ ", str(math_term_str))
        math_term_to_show = " " * (self.level[-1] + 2) + math_term_str + "\n"
        self.logger.info(math_term_to_show)

    def log_solution(
        self,
        variable: str,
        solution1: object,
        other_variable: str,
        solution2: object,
    ) -> None:
        self.logger.info("  %s = %s & %s = %s\n\n", variable, solution1, other_variable, solution2)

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
        math_term_str = re.sub(r"\\cdot", "·", str(math_term_str))
        math_term_str = re.sub(r"\\Rightarrow", " ⇒ ", str(math_term_str))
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
