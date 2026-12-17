from time import perf_counter
from io import StringIO
from contextlib import redirect_stdout

from lexer import tokenize
from parser import Parser
from compiler import Compiler
from compiler_optimized import OptimizedCompiler
from interpreter import interpret
from vm import run


# Исходная программа на языке Бауманец
source = """
программа Т {
    i = 0;
    s = 0;

    пока i < 20000 {
        s = s + i * (2 + 3);
        i = i + 1;
    }

    печать(s);
} конец
"""


# Аналогичная программа на Python
def python_program(n):
    i = 0
    s = 0

    while i < n:
        s = s + i * (2 + 3)
        i = i + 1

    print(s)


# Измерение среднего времени выполнения
def measure(function, argument):
    times = []

    for i in range(5):
        output = StringIO()

        with redirect_stdout(output):
            start = perf_counter()
            function(argument)
            end = perf_counter()

        times.append(end - start)

        assert output.getvalue() == "999950000\n"

    return sum(times) / len(times)


# Главная функция
def main():
    tokens = tokenize(source)
    tree = Parser(tokens).parse_program()

    compiler = Compiler()
    compiler.compile_program(tree)

    optimized = OptimizedCompiler()
    optimized.compile_program(tree)

    python_time = measure(python_program, 20000)
    interpreter_time = measure(interpret, tree)
    vm_time = measure(run, compiler)
    optimized_time = measure(run, optimized)

    print("Количество повторений: 5")
    print("Количество итераций цикла: 20000")
    print("Результат выполнения: 999950000")

    print("\nКоличество инструкций:")
    print("Без оптимизации:", len(compiler.code))
    print("С оптимизацией:", len(optimized.code))

    print("\nСреднее время выполнения:")
    print(f"Python:              {python_time:.6f} с")
    print(f"Интерпретатор AST:   {interpreter_time:.6f} с")
    print(f"ВМ без оптимизации:  {vm_time:.6f} с")
    print(f"ВМ с оптимизацией:   {optimized_time:.6f} с")


if __name__ == "__main__":
    main()