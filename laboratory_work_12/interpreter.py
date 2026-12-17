# Сигнал завершения программы
class ReturnSignal(Exception):
    pass


class Interpreter:
    def __init__(self):
        self.variables = {}

    # Получение значения переменной
    def read_variable(self, name):
        value = self.variables.get(name)

        if value is None:
            raise RuntimeError("переменная не инициализирована")

        return value

    # Вычисление выражений
    def evaluate(self, node):
        if node.kind == "Число" or node.kind == "Строка":
            return node.value

        elif node.kind == "Имя":
            return self.read_variable(node.name)

        elif node.kind == "БинОп":
            left = self.evaluate(node.l)
            right = self.evaluate(node.r)

            if node.op == "+":
                return left + right
            elif node.op == "-":
                return left - right
            elif node.op == "*":
                return left * right
            elif node.op == "/":
                if right == 0:
                    raise RuntimeError("деление на ноль")
                return left / right
            elif node.op == "%":
                if right == 0:
                    raise RuntimeError("деление на ноль")
                return left % right
            elif node.op == "==":
                return left == right
            elif node.op == "!=":
                return left != right
            elif node.op == "<":
                return left < right
            elif node.op == ">":
                return left > right
            elif node.op == "<=":
                return left <= right
            elif node.op == ">=":
                return left >= right
            elif node.op == "&&":
                return bool(left) and bool(right)
            elif node.op == "||":
                return bool(left) or bool(right)

        elif node.kind == "УнОп":
            value = self.evaluate(node.operand)

            if node.op == "-":
                return -value
            elif node.op == "+":
                return +value
            elif node.op == "!":
                return not value

        raise TypeError(f"неизвестное выражение: {node.kind}")

    # Выполнение оператора
    def execute_stmt(self, node):
        if node.kind == "Объявл":
            if node.init is not None:
                value = self.evaluate(node.init)
            else:
                value = None

            self.variables[node.name] = value

        elif node.kind == "Присв":
            if node.op == "=":
                self.variables[node.name] = self.evaluate(node.expr)

            elif node.op == "+=":
                left = self.read_variable(node.name)
                right = self.evaluate(node.expr)
                self.variables[node.name] = left + right

            elif node.op == "-=":
                left = self.read_variable(node.name)
                right = self.evaluate(node.expr)
                self.variables[node.name] = left - right

        elif node.kind == "Печать":
            values = []

            for arg in node.args:
                values.append(self.evaluate(arg))

            print(*values)

        elif node.kind == "Если":
            if self.evaluate(node.cond):
                self.execute_statements(node.then)
            elif node.els is not None:
                self.execute_statements(node.els)

        elif node.kind == "Пока":
            while self.evaluate(node.cond):
                self.execute_statements(node.body)

        elif node.kind == "Блок":
            self.execute_statements(node.body)

        elif node.kind == "Возврат":
            if node.expr is not None:
                self.evaluate(node.expr)

            raise ReturnSignal()

        else:
            raise TypeError(f"неизвестный оператор: {node.kind}")

    # Выполнение последовательности операторов
    def execute_statements(self, statements):
        for stmt in statements:
            self.execute_stmt(stmt)


# Интерпретация программы
def interpret(tree):
    interpreter = Interpreter()

    try:
        interpreter.execute_statements(tree.body)
    except ReturnSignal:
        pass