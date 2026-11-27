from pathlib import Path
import pytest
from lexer import Lexer, LexError

# Чтение исходного файла
def read_source(name):
    path = Path(__file__).parent / name
    return path.read_text(encoding="utf-8")

# Проверка полученных токенов
def check_tokens(name, expected):
    source = read_source(name)
    tokens = Lexer(source).tokenize()

    result = []
    for token in tokens:
        result.append(
            (token.type, token.value, token.line, token.col)
        )

    assert result == expected

# Позитивные тесты
def test_positive_01():
    expected = [
        ("DIR", '# include "lib.bmstu"', 1, 1),
        ("DIR", "# define MAX 100", 2, 5),
        ("KW", "программа", 3, 1),
        ("ID", "x", 4, 5),
        ("SEP", ":", 4, 7),
        ("ID", "целое", 4, 9),
        ("OP", "=", 4, 15),
        ("INT", "25", 4, 17),
        ("SEP", ";", 4, 19),
        ("KW", "конец", 5, 1),
        ("EOF", "", 6, 1)
    ]
    check_tokens("positive_01.src", expected)

def test_positive_02():
    expected = [
        ("DIR", "# define N 10", 1, 5),
        ("KW", "программа", 2, 1),
        ("ID", "x", 3, 5),
        ("OP", "=", 3, 7),
        ("HEX", "0xFF", 3, 9),
        ("OP", "+", 3, 14),
        ("BIN", "0b1010", 3, 16),
        ("SEP", ";", 3, 22),
        ("ID", "y", 4, 5),
        ("OP", "=", 4, 7),
        ("FLOAT", "3.14e-2", 4, 9),
        ("SEP", ";", 4, 16),
        ("ID", "text", 5, 5),
        ("OP", "=", 5, 10),
        ("STR", "Hello\n", 5, 12),
        ("SEP", ";", 5, 21),
        ("ID", "x", 8, 5),
        ("OP", "+=", 8, 7),
        ("INT", "1", 8, 10),
        ("SEP", ";", 8, 11),
        ("KW", "конец", 9, 1),
        ("EOF", "", 10, 1)
    ]
    check_tokens("positive_02.src", expected)

def test_positive_03():
    expected = [
        ("KW", "программа", 1, 1),
        ("KW", "функция", 2, 1),
        ("ID", "проверка", 2, 9),
        ("SEP", "(", 2, 17),
        ("SEP", ")", 2, 18),
        ("SEP", "{", 2, 20),
        ("KW", "если", 3, 5),
        ("SEP", "(", 3, 10),
        ("KW", "истина", 3, 11),
        ("SEP", ")", 3, 17),
        ("SEP", "{", 3, 19),
        ("KW", "возврат", 4, 9),
        ("KW", "ложь", 4, 17),
        ("SEP", ";", 4, 21),
        ("SEP", "}", 5, 5),
        ("KW", "иначе", 5, 7),
        ("SEP", "{", 5, 13),
        ("KW", "пока", 6, 9),
        ("SEP", "(", 6, 14),
        ("KW", "ложь", 6, 15),
        ("SEP", ")", 6, 19),
        ("SEP", "{", 6, 21),
        ("SEP", "}", 6, 22),
        ("SEP", "}", 7, 5),
        ("SEP", "}", 8, 1),
        ("KW", "конец", 9, 1),
        ("EOF", "", 10, 1)
    ]
    check_tokens("positive_03.src", expected)

def test_positive_04():
    expected = [
        ("ID", "x", 1, 1),
        ("OP", "=", 1, 3),
        ("INT", "10", 1, 5),
        ("SEP", ";", 1, 7),
        ("ID", "_count", 2, 1),
        ("OP", "=", 2, 8),
        ("INT", "20", 2, 10),
        ("SEP", ";", 2, 12),
        ("ID", "value123", 3, 1),
        ("OP", "=", 3, 10),
        ("INT", "30", 3, 12),
        ("SEP", ";", 3, 14),
        ("ID", "счёт", 4, 1),
        ("OP", "=", 4, 6),
        ("INT", "40", 4, 8),
        ("SEP", ";", 4, 10),
        ("EOF", "", 5, 1)
    ]
    check_tokens("positive_04.src", expected)

def test_positive_05():
    expected = [
        ("ID", "a", 1, 1),
        ("OP", "=", 1, 3),
        ("INT", "123", 1, 5),
        ("SEP", ";", 1, 8),
        ("ID", "b", 2, 1),
        ("OP", "=", 2, 3),
        ("HEX", "0xFE", 2, 5),
        ("SEP", ";", 2, 9),
        ("ID", "c", 3, 1),
        ("OP", "=", 3, 3),
        ("BIN", "0b1101", 3, 5),
        ("SEP", ";", 3, 11),
        ("ID", "d", 4, 1),
        ("OP", "=", 4, 3),
        ("FLOAT", "2.75", 4, 5),
        ("SEP", ";", 4, 9),
        ("ID", "e", 5, 1),
        ("OP", "=", 5, 3),
        ("FLOAT", "5e+3", 5, 5),
        ("SEP", ";", 5, 9),
        ("EOF", "", 6, 1)
    ]
    check_tokens("positive_05.src", expected)

def test_positive_06():
    expected = [("ID", "a", 1, 1),
                ("OP", "=", 1, 3),
                ("STR", "Привет", 1, 5),
                ("SEP", ";", 1, 13),
                ("ID", "b", 2, 1),
                ("OP", "=", 2, 3),
                ("STR", "Hello\nWorld", 2, 5),
                ("SEP", ";", 2, 19),
                ("ID", "c", 3, 1),
                ("OP", "=", 3, 3),
                ("STR", "A\tB", 3, 5),
                ("SEP", ";", 3, 11),
                ("ID", "d", 4, 1),
                ("OP", "=", 4, 3),
                ("STR", '"текст"', 4, 5),
                ("SEP", ";", 4, 16),
                ("ID", "e", 5, 1),
                ("OP", "=", 5, 3),
                ("STR", "\\", 5, 5),
                ("SEP", ";", 5, 9),
                ("EOF", "", 6, 1)
    ]
    check_tokens("positive_06.src", expected)

def test_positive_07():
    expected = [
        ("ID", "x", 1, 1),
        ("OP", "=", 1, 3),
        ("INT", "10", 1, 5),
        ("OP", "+", 1, 8),
        ("INT", "5", 1, 10),
        ("OP", "-", 1, 12),
        ("INT", "2", 1, 14),
        ("OP", "*", 1, 16),
        ("INT", "3", 1, 18),
        ("OP", "/", 1, 20),
        ("INT", "4", 1, 22),
        ("OP", "%", 1, 24),
        ("INT", "2", 1, 26),
        ("SEP", ";", 1, 27),
        ("ID", "x", 2, 1),
        ("OP", "+=", 2, 3),
        ("INT", "5", 2, 6),
        ("SEP", ";", 2, 7),
        ("ID", "x", 3, 1),
        ("OP", "-=", 3, 3),
        ("INT", "2", 3, 6),
        ("SEP", ";", 3, 7),
        ("ID", "x", 4, 1),
        ("OP", "++", 4, 2),
        ("SEP", ";", 4, 4),
        ("EOF", "", 5, 1)
    ]
    check_tokens("positive_07.src", expected)

def test_positive_08():
    expected = [
        ("ID", "a", 1, 1),
        ("OP", "==", 1, 3),
        ("ID", "b", 1, 6),
        ("SEP", ";", 1, 7),
        ("ID", "a", 2, 1),
        ("OP", "!=", 2, 3),
        ("ID", "b", 2, 6),
        ("SEP", ";", 2, 7),
        ("ID", "a", 3, 1),
        ("OP", "<", 3, 3),
        ("ID", "b", 3, 5),
        ("SEP", ";", 3, 6),
        ("ID", "a", 4, 1),
        ("OP", ">", 4, 3),
        ("ID", "b", 4, 5),
        ("SEP", ";", 4, 6),
        ("ID", "a", 5, 1),
        ("OP", "<=", 5, 3),
        ("ID", "b", 5, 6),
        ("SEP", ";", 5, 7),
        ("ID", "a", 6, 1),
        ("OP", ">=", 6, 3),
        ("ID", "b", 6, 6),
        ("SEP", ";", 6, 7),
        ("ID", "a", 7, 1),
        ("OP", "&&", 7, 3),
        ("ID", "b", 7, 6),
        ("OP", "||", 7, 8),
        ("OP", "!", 7, 11),
        ("ID", "c", 7, 12),
        ("SEP", ";", 7, 13),
        ("EOF", "", 8, 1)
    ]
    check_tokens("positive_08.src", expected)

def test_positive_09():
    expected = [
        ("ID", "a", 2, 1),
        ("SEP", "[", 2, 2),
        ("INT", "0", 2, 3),
        ("SEP", "]", 2, 4),
        ("OP", "=", 2, 6),
        ("INT", "5", 2, 8),
        ("SEP", ";", 2, 9),
        ("ID", "печать", 5, 1),
        ("SEP", "(", 5, 7),
        ("ID", "a", 5, 8),
        ("SEP", "[", 5, 9),
        ("INT", "0", 5, 10),
        ("SEP", "]", 5, 11),
        ("SEP", ",", 5, 12),
        ("ID", "x", 5, 14),
        ("SEP", ")", 5, 15),
        ("SEP", ";", 5, 16),
        ("ID", "x", 6, 1),
        ("SEP", ".", 6, 2),
        ("ID", "y", 6, 3),
        ("SEP", ";", 6, 4),
        ("EOF", "", 7, 1)
    ]
    check_tokens("positive_09.src", expected)

def test_positive_10():
    expected = [
        ("DIR", '#include "math.bmstu"', 1, 1),
        ("DIR", "#define MAX 100", 2, 1),
        ("ID", "x", 3, 1),
        ("OP", "=", 3, 3),
        ("INT", "5", 3, 5),
        ("SEP", ";", 3, 6),
        ("DIR", "# define MIN 0", 4, 5),
        ("DIR", '# include "lib.bmstu"', 6, 1),
        ("EOF", "", 7, 1)
    ]
    check_tokens("positive_10.src", expected)

# Негативные тесты
@pytest.mark.parametrize("name, msg, line, col", [
    ("negative_01.src", "неожиданный символ '#'", 1, 8),
    ("negative_02.src", "неизвестная директива 'define2'", 1, 1),
    ("negative_03.src", "отсутствует имя директивы", 1, 1),
    ("negative_04.src", "недопустимый символ '@'", 1, 5),
    ("negative_05.src", "строка не закрыта до конца файла", 1, 8),
    ("negative_06.src", "перевод строки внутри литерала", 1, 14),
    ("negative_07.src", "незакрытый блочный комментарий", 1, 1),
    ("negative_08.src", "ожидаются цифры после '0x'", 1, 5),
    ("negative_09.src", "ожидаются цифры в экспоненте", 1, 8),
    ("negative_10.src", "ожидаются цифры после точки", 1, 7)
])
def test_negative(name, msg, line, col):
    source = read_source(name)

    with pytest.raises(LexError) as error:
        Lexer(source).tokenize()
    assert error.value.msg == msg
    assert error.value.line == line
    assert error.value.col == col