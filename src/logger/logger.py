from abc import abstractmethod


class Logger:
    @abstractmethod
    def log_method_header(
        self,
        method_name: str,
        variable: str,
        equation1: object,
        equation2: object,
    ) -> object | None:
        pass

    @abstractmethod
    def log_result(self, math_term: object) -> None:
        pass

    @abstractmethod
    def enter_section(self, section_name: str, level: int, label: str = "") -> object | None:
        pass

    @abstractmethod
    def exit_section(self, section: object) -> None:
        pass

    @abstractmethod
    def enter_itemize(self) -> None:
        pass

    @abstractmethod
    def exit_itemize(self) -> None:
        pass

    @abstractmethod
    def add_item(self, text: str, *values: object) -> None:
        pass

    @abstractmethod
    def info(self, text: str, *values: object, first_of_row: bool = False) -> None:
        pass

    @abstractmethod
    def show_math(self, math_term: object, end_text: str = "\n") -> None:
        pass

    @abstractmethod
    def log_solution(
        self,
        variable: str,
        solution1: object,
        other_variable: str,
        solution2: object,
    ) -> None:
        pass

    @abstractmethod
    def label_section(self, section: object, label: str) -> None:
        pass

    @abstractmethod
    def get_section_ref(self, label: str) -> str:
        pass

    def generate_pdf(self) -> None:
        pass
