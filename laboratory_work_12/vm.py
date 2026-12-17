def run(compiler):
    stack = []
    variables = [None] * len(compiler.names)

    code = compiler.code
    ip = 0

    while ip < len(code):
        instr = code[ip]
        ip += 1

        op = instr.op
        arg = instr.arg

        if op == "LOAD_CONST":
            stack.append(compiler.consts[arg])

        elif op == "LOAD_VAR":
            if variables[arg] is None:
                raise RuntimeError("переменная не инициализирована")

            stack.append(variables[arg])

        elif op == "STORE_VAR":
            variables[arg] = stack.pop()

        elif op == "ADD":
            right = stack.pop()
            left = stack.pop()
            stack.append(left + right)

        elif op == "SUB":
            right = stack.pop()
            left = stack.pop()
            stack.append(left - right)

        elif op == "MUL":
            right = stack.pop()
            left = stack.pop()
            stack.append(left * right)

        elif op == "DIV":
            right = stack.pop()
            left = stack.pop()

            if right == 0:
                raise RuntimeError("деление на ноль")

            stack.append(left / right)

        elif op == "MOD":
            right = stack.pop()
            left = stack.pop()

            if right == 0:
                raise RuntimeError("деление на ноль")

            stack.append(left % right)

        elif op == "UMINUS":
            stack.append(-stack.pop())

        elif op == "UPLUS":
            stack.append(+stack.pop())

        elif op == "EQ":
            right = stack.pop()
            left = stack.pop()
            stack.append(left == right)

        elif op == "NE":
            right = stack.pop()
            left = stack.pop()
            stack.append(left != right)

        elif op == "LT":
            right = stack.pop()
            left = stack.pop()
            stack.append(left < right)

        elif op == "GT":
            right = stack.pop()
            left = stack.pop()
            stack.append(left > right)

        elif op == "LE":
            right = stack.pop()
            left = stack.pop()
            stack.append(left <= right)

        elif op == "GE":
            right = stack.pop()
            left = stack.pop()
            stack.append(left >= right)

        elif op == "AND":
            right = stack.pop()
            left = stack.pop()
            stack.append(bool(left) and bool(right))

        elif op == "OR":
            right = stack.pop()
            left = stack.pop()
            stack.append(bool(left) or bool(right))

        elif op == "NOT":
            stack.append(not stack.pop())

        elif op == "JUMP_IF_FALSE":
            if not stack.pop():
                ip = arg

        elif op == "JUMP_FWD" or op == "LOOP":
            ip = arg

        elif op == "DUP":
            stack.append(stack[-1])

        elif op == "POP":
            stack.pop()

        elif op == "PRINT":
            if arg is None:
                print(stack.pop())
            else:
                values = []

                for i in range(arg):
                    values.append(stack.pop())

                values.reverse()
                print(*values)

        elif op == "HALT":
            if stack:
                raise RuntimeError("стек не пуст после HALT")

            return

        else:
            raise RuntimeError(f"неизвестная инструкция: {op}")

    raise RuntimeError("отсутствует инструкция HALT")