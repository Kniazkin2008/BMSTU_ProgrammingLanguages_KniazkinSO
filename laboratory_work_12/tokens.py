from dataclasses import dataclass


@dataclass
class Token:
    type: str
    value: str
    line: int
    col: int

    def __repr__(self) -> str:
        return f"{self.type}({self.value!r}) [{self.line}:{self.col}]"


KEYWORDS = {"если", "иначе", "пока", "возврат", "функция",
            "истина", "ложь", "программа", "конец",
            "печать", "целое", "цел", "вещ",
            "вещественное", "строка"}

SINGLE = set("+-*/%=<>!(){}[],;:.")

DOUBLE = {"==", "!=", "<=", ">=", "+=", "-=", "&&", "||", "++"}

SEPARATORS = set("(){}[],;:.")

DIRECTIVES = {"include", "define"}

KW, ID, INT, FLOAT, STR, OP, SEP, EOF = (
    "KW", "ID", "INT", "FLOAT", "STR", "OP", "SEP", "EOF")

HEX, BIN = "HEX", "BIN"