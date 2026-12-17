import pytest
import random

from io import StringIO
from contextlib import redirect_stdout

from lexer import tokenize
from parser import Parser
from compiler import Compiler
from compiler_optimized import OptimizedCompiler
from interpreter import interpret
from vm import run


# Построение синтаксического дерева
def parse(source):
    source = "программа Т { " + source + " } конец"
    tokens = tokenize(source)
    return Parser(tokens).parse_program()


# Получение результата выполнения
def get_output(function, argument):
    output = StringIO()

    with redirect_stdout(output):
        function(argument)

    return output.getvalue()


# Сравнение результатов выполнения
def check_result(source, expected):
    tree = parse(source)

    compiler = Compiler()
    compiler.compile_program(tree)

    optimized = OptimizedCompiler()
    optimized.compile_program(tree)

    assert get_output(interpret, tree) == expected
    assert get_output(run, compiler) == expected
    assert get_output(run, optimized) == expected


# Проверка формирования байткода
def test_bytecode():
    tree = parse("x = 3; печать(x * x + 1);")

    compiler = Compiler()
    compiler.compile_program(tree)

    result = []

    for instr in compiler.code:
        result.append((instr.op, instr.arg))

    expected = [
        ("LOAD_CONST", 0),
        ("STORE_VAR", 0),
        ("LOAD_VAR", 0),
        ("LOAD_VAR", 0),
        ("MUL", None),
        ("LOAD_CONST", 1),
        ("ADD", None),
        ("PRINT", None),
        ("HALT", None)
    ]

    assert result == expected


# Проверка арифметических операций
def test_arithmetic():
    check_result(
        "печать(10 - 3, 12 / 3, 10 % 3, 2 + 3 * 4);",
        "7 4.0 1 14\n"
    )


# Проверка присваивания
def test_assignment():
    check_result(
        "a = 5; b = a; c = b; печать(c);",
        "5\n"
    )


# Проверка индивидуального варианта
def test_variant():
    check_result(
        "a = 10; a += 2 * 3; a -= 1 + 2; печать(a);",
        "13\n"
    )


# Проверка условного оператора
@pytest.mark.parametrize("value, expected", [
    (1, "10\n"),
    (3, "20\n")
])
def test_if(value, expected):
    source = (
        f"a = {value}; "
        "если a < 2 { печать(10); } "
        "иначе { печать(20); }"
    )

    check_result(source, expected)


# Проверка адресов переходов
def test_jumps():
    tree = parse(
        "a = 1; "
        "если a < 2 { печать(10); } "
        "иначе { печать(20); }"
    )

    compiler = Compiler()
    compiler.compile_program(tree)

    assert compiler.code[5].op == "JUMP_IF_FALSE"
    assert compiler.code[5].arg == 9

    assert compiler.code[8].op == "JUMP_FWD"
    assert compiler.code[8].arg == 11


# Проверка вложенных циклов
def test_nested_loops():
    source = (
        "i = 0; s = 0; "
        "пока i < 3 { "
        "j = 0; "
        "пока j < 2 { "
        "s += 1; "
        "j += 1; "
        "} "
        "i += 1; "
        "} "
        "печать(s);"
    )

    check_result(source, "6\n")

# Проверка ошибок выполнения
@pytest.mark.parametrize("source, message", [
    ("печать(10 / 0);", "деление на ноль"),
    ("печать(10 % 0);", "деление на ноль"),
    ("печать(x);", "переменная не инициализирована"),
    ("x : целое; печать(x);", "переменная не инициализирована")
])
def test_errors(source, message):
    tree = parse(source)

    compiler = Compiler()
    compiler.compile_program(tree)

    optimized = OptimizedCompiler()
    optimized.compile_program(tree)

    with pytest.raises(RuntimeError, match=message):
        interpret(tree)

    with pytest.raises(RuntimeError, match=message):
        run(compiler)

    with pytest.raises(RuntimeError, match=message):
        run(optimized)

# Проверка инварианта стека
def test_stack():
    compiler = Compiler()

    compiler.emit("LOAD_CONST", compiler.const_index(10))
    compiler.emit("HALT")

    with pytest.raises(RuntimeError, match="стек не пуст после HALT"):
        run(compiler)

# Проверка свёртки констант
def test_optimization():
    tree = parse("a = 2 + 3 * 4; печать(a);")

    compiler = Compiler()
    compiler.compile_program(tree)

    optimized = OptimizedCompiler()
    optimized.compile_program(tree)

    assert len(compiler.code) == 9
    assert len(optimized.code) == 5

    assert get_output(run, compiler) == "14\n"
    assert get_output(run, optimized) == "14\n"


# Проверка 50 случайных программ
@pytest.mark.parametrize("number", range(50))
def test_random(number):
    generator = random.Random(number)

    a = generator.randint(1, 100)
    b = generator.randint(1, 20)
    c = generator.randint(1, 20)
    n = generator.randint(1, 10)

    source = (
        f"x = {a}; "
        f"x += {b} * {c}; "
        "i = 0; "
        f"пока i < {n} {{ "
        f"x -= {b}; "
        "i += 1; "
        "} "
        "печать(x);"
    )

    expected = a + b * c - n * b

    check_result(source, str(expected) + "\n")

