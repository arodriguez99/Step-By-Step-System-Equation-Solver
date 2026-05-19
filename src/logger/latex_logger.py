from copy import deepcopy
from typing import Any, cast

from pylatex import Command, Document, Itemize, Math, Package
from pylatex.basic import MediumText
from pylatex.section import Chapter, Section, Subsection, Subsubsection
from pylatex.utils import NoEscape

from src.logger.logger import Logger


class LatexLogger(Logger):
    LEVELS = (Chapter, Section, Subsection, Subsubsection)

    def __init__(self) -> None:
        super().__init__()
        geometry_options = {
            "tmargin": "1in",
            "bmargin": "1in",
            "lmargin": "1.5in",
            "rmargin": "1.5in",
        }
        self.doc = Document(geometry_options=geometry_options)
        self.doc.packages.append(Package("amssymb"))
        self.doc.packages.append(Package("pifont"))
        self.doc.preamble.append(NoEscape(r"\newcommand{\cmark}{\ding{51}}"))
        self.doc.preamble.append(NoEscape(r"\newcommand{\xmark}{\ding{55}}"))
        self.doc.preamble.append(Command("title", "Sistemas de equaciones"))
        self.doc.preamble.append(Command("author", "Armando Rodriguez Ramos"))
        self.doc.preamble.append(Command("date", NoEscape(r"\today")))
        self.doc.append(NoEscape(r"\maketitle"))
        self.itemizer_ctx, self.itemizer = [], []
        self.actual_header = None

    def show_math(self, math_term: object, end_text: str = "\n") -> None:
        self.doc.append(Math(data=deepcopy(math_term), inline=True))
        if end_text and end_text.isspace() and "\n" not in end_text:
            # Preserve explicit spacing after inline math (plain spaces are collapsed by TeX).
            self.doc.append(NoEscape(r"\ " * len(end_text)))
            return
        self.doc.append(end_text)

    def enter_section(self, section_name: str, level: int, label: str = "") -> object:
        section = self.doc.create(LatexLogger.LEVELS[level](NoEscape(section_name)))
        entered_section = section.__enter__()
        if label:
            entered_section.append(NoEscape(rf"\label{{{label}}}"))
        return section

    def exit_section(self, section: object) -> None:
        cast("Any", section).__exit__(None, None, None)
        if section == self.actual_header:
            self.actual_header = None

    def enter_itemize(self) -> None:
        itemizer_ctx = self.doc.create(Itemize())
        self.itemizer_ctx.append(itemizer_ctx)
        itemizer = itemizer_ctx.__enter__()
        self.itemizer.append(itemizer)

    def add_item(self, text: str, *values: object) -> None:
        if not len(self.itemizer):
            msg = "Itemize section has not been started"
            raise RuntimeError(msg)
        self.itemizer[-1].add_item(text % values)

    def exit_itemize(self) -> None:
        if not len(self.itemizer_ctx):
            msg = "Itemize section has not been started"
            raise RuntimeError(msg)
        self.itemizer_ctx[-1].__exit__(None, None, None)
        self.itemizer_ctx.pop(-1)
        self.itemizer.pop(-1)

    def log_header(
        self,
        section_name: str,
        equation1: object,
        equation2: object,
    ) -> object:
        section = self.enter_section(section_name + "\n", 1)
        self.doc.append(MediumText("Equación 1: "))
        self.show_math(equation1)
        self.doc.append(MediumText("Equación 2: "))
        self.show_math(equation2)
        self.actual_header = section
        return section

    def log_result(self, math_term: object, end_text: str = "") -> None:
        self.doc.append(Math(data=deepcopy(math_term)))
        _ = end_text

    def log_no_solutions(self, equation: object) -> None:
        subsection = self.enter_section("No hay solución!\n", 2)
        self.info(
            "Como hemos llegado a un punto donde los dos lados de la equación son diferentes:"
        )
        self.log_result(equation)
        self.info("Podemos concluir que el sistema de equaciones no tiene ninguna solución!")
        self.exit_section(subsection)
        self.exit_section(self.actual_header)

    def log_inf_solutions(self, equation: object) -> None:
        subsection = self.enter_section("Hay infinitas soluciones!\n", 2)
        self.info("Como hemos llegado a un punto donde los dos lados de la equación son iguales:")
        self.log_result(equation)
        self.info("Podemos concluir que el sistema de equaciones tiene infinitas soluciones!")
        self.exit_section(subsection)
        self.exit_section(self.actual_header)

    def log_solution(
        self,
        variable: str,
        solution1: object,
        other_variable: str,
        solution2: object,
    ) -> None:
        self.doc.append(
            Math(
                data=[
                    f"{variable} = {solution1}",
                    NoEscape(r"\qquad \& \qquad"),
                    f"{other_variable} = {solution2}",
                ]
            )
        )

    def info(self, text: str, *values: object, first_of_row: bool = False) -> None:  # noqa: ARG002
        self.doc.append(NoEscape(text % values))

    def get_section_ref(self, label: str) -> str:
        """Return a LaTeX reference to a labeled section."""
        return NoEscape(rf"\ref{{{label}}}")

    def generate_pdf(self, name: str = "result") -> None:
        self.doc.generate_pdf(name, clean_tex=True)
