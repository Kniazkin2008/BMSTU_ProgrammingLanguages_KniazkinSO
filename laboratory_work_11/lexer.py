from tokens import Token, KEYWORDS, SINGLE, DOUBLE, SEPARATORS, DIRECTIVES

class Lexer:
    def __init__(self, source: str, parser_mode=False):
        self.src = source
        self.pos = 0
        self.line = 1
        self.col = 1
        self.line_start = True #для определения начала строки
        self.parser_mode = parser_mode

    def advance(self) -> str: #читаю текущий символ и перехожу к следующему
        ch = self.src[self.pos]
        self.pos += 1

        if ch == "\n":
            self.line += 1
            self.col = 1
            self.line_start = True

        elif ch == "\t":
            self.col += 4

        else:
            self.col += 1

            if ch != " ":
                self.line_start = False

        return ch

    def peek(self, offset: int = 0) -> str: #так тут смотрю следующий символ и остаюсь на месте
        i = self.pos + offset

        if i < len(self.src):
            return self.src[i]
        else:
            return ""

    def tokenize(self) -> list[Token]: #тут главный метод лексического анализатора
        tokens = []

        while self.pos < len(self.src):
            ch = self.peek()

            if ch.isspace():
                self.advance()

            elif ch == "#" and self.parser_mode:
                self.skip_line_comment()

            elif ch == "#" and self.line_start:
                tokens.append(self.read_directive())

            elif ch == "#":
                raise LexError("неожиданный символ '#'",
                               self.line, self.col)

            elif ch == "/" and self.peek(1) == "/":
                self.skip_line_comment()

            elif ch == "/" and self.peek(1) == "*":
                self.skip_block_comment()

            elif ch.isdigit() or (ch == "." and self.peek(1).isdigit()):
                tokens.append(self.read_number())

            elif ch.isalpha() or ch == "_":
                tokens.append(self.read_identifier())

            elif ch == '"':
                tokens.append(self.read_string())

            elif ch in SINGLE or ch + self.peek(1) in DOUBLE:
                tokens.append(self.read_operator())

            else:
                raise LexError(f"недопустимый символ {ch!r}",
                               self.line, self.col)

        tokens.append(Token("EOF", "", self.line, self.col))
        return tokens

    def read_operator(self) -> Token: #тут распознаём операторы и разделители
        line, col = self.line, self.col
        one = self.advance()
        two = one + self.peek()

        if two in DOUBLE:
            self.advance()
            return Token("OP", two, line, col)

        if one in SEPARATORS:
            kind = "SEP"
        else:
            kind = "OP"

        return Token(kind, one, line, col)

    def read_number(self) -> Token: #метод распознования числовых литералов
        line, col, start = self.line, self.col, self.pos

        if self.peek() == "0" and self.peek(1) in ("x", "X", "b", "B"):
            prefix = self.advance() + self.advance()

            if prefix.lower() == "0x":
                digits = "0123456789abcdefABCDEF"
                kind = "HEX"
            else:
                digits = "01"
                kind = "BIN"

            if not self.peek() or self.peek() not in digits:
                raise LexError(f"ожидаются цифры после {prefix!r}",
                               line, col)

            while self.peek() and self.peek() in digits:
                self.advance()

        else:
            kind = "INT"

            while self.peek().isdigit():
                self.advance()

            if self.peek() == ".":
                self.advance()
                kind = "FLOAT"

                if not self.peek().isdigit():
                    raise LexError("ожидаются цифры после точки",
                                   self.line, self.col)

                while self.peek().isdigit():
                    self.advance()

            if self.peek() in ("e", "E"):
                self.advance()
                kind = "FLOAT"

                if self.peek() in ("+", "-"):
                    self.advance()

                if not self.peek().isdigit():
                    raise LexError("ожидаются цифры в экспоненте",
                                   self.line, self.col)

                while self.peek().isdigit():
                    self.advance()
        lexeme = self.src[start:self.pos]
        return Token(kind, lexeme, line, col)

    def read_identifier(self) -> Token: #метод распознаёт идентификаторы и ключевые слова
        line, col, start = self.line, self.col, self.pos

        while self.peek().isalnum() or self.peek() == "_":
            self.advance()

        lexeme = self.src[start:self.pos]

        if lexeme in KEYWORDS:
            kind = "KW"
        else:
            kind = "ID"

        return Token(kind, lexeme, line, col)

    def read_string(self) -> Token: #метод распознаёт строковые литералы
        line, col = self.line, self.col
        self.advance()

        parts = []
        escapes = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}

        while True:
            ch = self.peek()

            if ch == "":
                raise LexError("незакрытый строковый литерал", line, col)

            if ch == "\n":
                raise LexError("перевод строки внутри литерала", self.line, self.col)

            if ch == '"':
                self.advance()
                return Token("STR", "".join(parts), line, col)

            if ch == "\\":
                esc_line, esc_col = self.line, self.col
                self.advance()
                esc = self.peek()

                if esc not in escapes:
                    raise LexError(f"неизвестная escape-последовательность \\{esc}", esc_line, esc_col)
                parts.append(escapes[esc])
                self.advance()
            else:
                parts.append(self.advance())

    def skip_line_comment(self): #метод пропускает однострочные комментарии
        while self.peek() not in ("", "\n"):
            self.advance()

    def skip_block_comment(self): #метод пропускает блочные комментарии
        line, col = self.line, self.col
        self.advance()
        self.advance()

        while self.peek() != "":
            if self.peek() == "*" and self.peek(1) == "/":
                self.advance()
                self.advance()
                return

            self.advance()

        raise LexError("незакрытый блочный комментарий", line, col)

    def read_directive(self) -> Token: #метод для директив
        line, col, start = self.line, self.col, self.pos
        self.advance()

        while self.peek() in (" ", "\t"):
            self.advance()

        name_start = self.pos

        while self.peek().isalnum() or self.peek() == "_":
            self.advance()

        name = self.src[name_start:self.pos]

        if name == "":
            raise LexError("отсутствует имя директивы", line, col)

        if name not in DIRECTIVES:
            raise LexError(f"неизвестная директива {name!r}",
                           line, col)

        while self.peek() not in ("", "\n"):
            self.advance()

        lexeme = self.src[start:self.pos]
        return Token("DIR", lexeme, line, col)


class LexError(Exception): #класс исключений, предназначенных для обработки лексических ошибок
    def __init__(self, msg, line, col):
        super().__init__(msg)
        self.msg = msg
        self.line = line
        self.col = col

    def where(self): #метод возвращает координаты ошибки в текстовом виде
        return f"[{self.line}:{self.col}]"

    def __str__(self): #метод, который определяет, как будет выглядеть сообщение при выводе исключения
        return f"LexError {self.where()}: {self.msg}"

def tokenize(src):
    return Lexer(src, True).tokenize()