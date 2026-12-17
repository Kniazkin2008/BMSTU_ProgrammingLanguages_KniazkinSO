from dataclasses import dataclass


@dataclass
class Instruction:
    op: str
    arg: int | None = None


class Compiler:
    def __init__(self):
        self.code = []
        self.consts = []
        self.names = {}

    # Добавление инструкции
    def emit(self, op, arg=None):
        self.code.append(Instruction(op, arg))
        return len(self.code) - 1

    # Получение индекса константы
    def const_index(self, value):
        for i in range(len(self.consts)):
            if type(self.consts[i]) == type(value) and self.consts[i] == value:
                return i

        self.consts.append(value)
        return len(self.consts) - 1

    # Получение индекса переменной
    def var_index(self, name):
        if name not in self.names:
            self.names[name] = len(self.names)

        return self.names[name]

    # Компиляция выражений
    def compile_expr(self, node):
        if node.kind == "Число" or node.kind == "Строка":
            self.emit("LOAD_CONST", self.const_index(node.value))

        elif node.kind == "Имя":
            self.emit("LOAD_VAR", self.var_index(node.name))

        elif node.kind == "БинОп":
            self.compile_expr(node.l)
            self.compile_expr(node.r)

            operations = {
                "+": "ADD",
                "-": "SUB",
                "*": "MUL",
                "/": "DIV",
                "%": "MOD",
                "==": "EQ",
                "!=": "NE",
                "<": "LT",
                ">": "GT",
                "<=": "LE",
                ">=": "GE",
                "&&": "AND",
                "||": "OR"
            }

            self.emit(operations[node.op])

        elif node.kind == "УнОп":
            self.compile_expr(node.operand)

            if node.op == "-":
                self.emit("UMINUS")

            elif node.op == "!":
                self.emit("NOT")

            elif node.op == "+":
                self.emit("UPLUS")

        else:
            raise TypeError(f"неизвестное выражение: {node.kind}")

    # Компиляция операторов
    def compile_stmt(self, node):
        if node.kind == "Объявл":
            if node.init is not None:
                self.compile_expr(node.init)
            else:
                self.emit("LOAD_CONST", self.const_index(None))

            self.emit("STORE_VAR", self.var_index(node.name))

        elif node.kind == "Присв":
            index = self.var_index(node.name)

            if node.op == "=":
                self.compile_expr(node.expr)
                self.emit("STORE_VAR", index)

            elif node.op == "+=" or node.op == "-=":
                self.emit("LOAD_VAR", index)
                self.compile_expr(node.expr)

                if node.op == "+=":
                    self.emit("ADD")
                else:
                    self.emit("SUB")

                self.emit("DUP")
                self.emit("STORE_VAR", index)
                self.emit("POP")

        elif node.kind == "Печать":
            for arg in node.args:
                self.compile_expr(arg)

            if len(node.args) == 1:
                self.emit("PRINT")
            else:
                self.emit("PRINT", len(node.args))

        elif node.kind == "Если":
            self.compile_expr(node.cond)
            patch_then = self.emit("JUMP_IF_FALSE")

            for stmt in node.then:
                self.compile_stmt(stmt)

            patch_end = self.emit("JUMP_FWD")

            self.code[patch_then].arg = len(self.code)

            if node.els is not None:
                for stmt in node.els:
                    self.compile_stmt(stmt)

            self.code[patch_end].arg = len(self.code)

        elif node.kind == "Пока":
            loop_start = len(self.code)

            self.compile_expr(node.cond)
            patch_exit = self.emit("JUMP_IF_FALSE")

            for stmt in node.body:
                self.compile_stmt(stmt)

            self.emit("LOOP", loop_start)
            self.code[patch_exit].arg = len(self.code)

        elif node.kind == "Блок":
            for stmt in node.body:
                self.compile_stmt(stmt)

        elif node.kind == "Возврат":
            if node.expr is not None:
                self.compile_expr(node.expr)
                self.emit("POP")

            self.emit("HALT")

        else:
            raise TypeError(f"неизвестный оператор: {node.kind}")

    # Компиляция всей программы
    def compile_program(self, tree):
        for stmt in tree.body:
            self.compile_stmt(stmt)

        self.emit("HALT")