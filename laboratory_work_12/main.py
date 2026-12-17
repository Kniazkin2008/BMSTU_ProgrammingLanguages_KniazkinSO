import sys

from lexer import tokenize, LexError
from parser import Parser, ParseError
from compiler import Compiler
from vm import run
from disasm import disasm
from compiler_optimized import OptimizedCompiler


# Компиляция и исполнение программы
def execute(source):
    tokens = tokenize(source)
    tree = Parser(tokens).parse_program()

    compiler = Compiler()
    compiler.compile_program(tree)

    print("\nБайткод без оптимизации:")
    print(disasm(compiler))
    print("Количество инструкций:", len(compiler.code))

    print("\nРезультат выполнения:")
    run(compiler)

    optimized = OptimizedCompiler()
    optimized.compile_program(tree)

    print("\nБайткод с оптимизацией:")
    print(disasm(optimized))
    print("Количество инструкций:", len(optimized.code))

    print("\nРезультат выполнения:")
    run(optimized)


# Интерактивный режим
def repl():
    print("Язык программирования Бауманец")
    print("Для завершения введите exit")

    while True:
        try:
            source = input(">>> ").strip()

            if source == "exit":
                break

            if source == "":
                continue

            if not source.startswith("программа"):
                source = "программа Т { " + source + " } конец"

            execute(source)

        except (LexError, ParseError, RuntimeError, TypeError) as e:
            print(e)

        except UnicodeDecodeError:
            print("Ошибка кодировки. Повторите ввод.")
        except EOFError:
            break

# Главная функция
def main():
    if len(sys.argv) > 1:
        try:
            with open(sys.argv[1], encoding="utf-8") as f:
                source = f.read()

            execute(source)

        except (LexError, ParseError, RuntimeError, TypeError, OSError) as e:
            print(e)
            return 1

    else:
        repl()

    return 0


if __name__ == "__main__":
    sys.exit(main())