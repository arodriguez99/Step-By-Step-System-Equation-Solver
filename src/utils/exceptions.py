from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.components.equation import Equation


class NoSolutionsError(Exception):
    def __init__(self, equation: "Equation") -> None:
        super().__init__(equation)


class InfiniteSolutionsError(Exception):
    def __init__(self, equation: "Equation") -> None:
        super().__init__(equation)
