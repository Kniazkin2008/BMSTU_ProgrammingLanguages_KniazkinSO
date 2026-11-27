import sys
from lexer import Lexer, LexError

def print_table(tokens):
    width = 25

    for token in tokens:
        width = max(width, len(repr(token.value)))

    border = "+-----+" + "-" * (width + 2) + "+-------+--------+---------+"

    print(border)
    print(f"| {'№':^3} | {'Значение':<{width}} | {'Тип':^5} | {'Строка':^6} | {'Столбец':^7} |")
    print(border)

    for i, token in enumerate(tokens, 1):
        print(f"| {i:^3} | {token.value!r:<{width}} | {token.type:^5} | {token.line:^6} | {token.col:^7} |")

    print(border)

def main():
    if len(sys.argv) < 2:
        print("Укажите имя исходного файла")
        return

    filename = sys.argv[1]

    with open(filename, encoding="utf-8") as file:
        source = file.read()

    try:
        lexer = Lexer(source)
        tokens = lexer.tokenize()

        print_table(tokens)

    except LexError as error:
        print(error)

if __name__ == "__main__":
    main()