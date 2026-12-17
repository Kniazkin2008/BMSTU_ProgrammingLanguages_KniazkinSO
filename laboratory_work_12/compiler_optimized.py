from compiler import Compiler


class OptimizedCompiler(Compiler):

    # Вычисление постоянных выражений
    def constant_value(self, node):
        if node.kind == "Число" or node.kind == "Строка":
            return node.value

        if node.kind == "УнОп":
            value = self.constant_value(node.operand)

            if value is None:
                return None

            try:
                if node.op == "-":
                    return -value

                elif node.op == "+":
                    return +value

                elif node.op == "!":
                    return not value

            except (ArithmeticError, TypeError):
                return None

        if node.kind == "БинОп":
            left = self.constant_value(node.l)
            right = self.constant_value(node.r)

            if left is None or right is None:
                return None

            try:
                if node.op == "+":
                    return left + right

                elif node.op == "-":
                    return left - right

                elif node.op == "*":
                    return left * right

                elif node.op == "/":
                    return left / right

                elif node.op == "%":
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

            except (ArithmeticError, TypeError):
                return None

        return None

    # Компиляция с оптимизацией
    def compile_expr(self, node):
        value = self.constant_value(node)

        if value is not None:
            self.emit("LOAD_CONST", self.const_index(value))
        else:
            super().compile_expr(node)