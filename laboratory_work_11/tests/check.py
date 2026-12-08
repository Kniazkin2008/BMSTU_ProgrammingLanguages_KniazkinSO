import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lexer import tokenize, LexError
from parser import Parser, ParseError

OK, FAIL = 0, 0

def line_col(src, idx):
    line = src.count("\n", 0, idx) + 1
    col = idx - (src.rfind("\n", 0, idx) + 1) + 1
    return line, col

def run(src):
    try:
        toks = tokenize(src)
    except LexError as e:
        return None, f"LexError {e.where()}: {e.msg}"

    try:
        tree = Parser(toks).parse_program()
    except ParseError as e:
        return None, f"ParseError {e.where()}: {e.msg}"
    return tree, None

def walk(n):
    yield n

    for k in ("l", "r", "operand", "cond", "init", "expr"):
        v = getattr(n, k, None)
        if v is not None:
            yield from walk(v)

    for attr in ("body", "then", "els", "args"):
        v = getattr(n, attr, None)
        if isinstance(v, list):
            for s in v:
                yield from walk(s)

def decls(tree):
    return {n.name: n for n in walk(tree) if n.kind == "Объявл"}

def check(num, cond, actual=""):
    global OK, FAIL

    if cond:
        OK += 1
        print(f"[{num:02d}] PASS    {actual}")
    else:
        FAIL += 1
        print(f"[{num:02d}] FAIL    {actual}")

# 1. Структура программы
src = "программа Т { x : целое = 2 + 3; } конец"
t, err = run(src)
check(1, t is not None and t.kind == "Программа", "Программа")

# 2. Объявление с инициализацией и без
src = 'программа Т { x : целое; y : строка = "текст"; } конец'
t, err = run(src)
d = decls(t) if t else {}
check(2, t and d["x"].init is None and d["y"].init.kind == "Строка", "Объявл")

# 3. Числовые литералы
src = "программа Т { a : вещ = 3.14; b : целое = 0x1F; c : целое = 0b1010; d : вещ = 1e-5; } конец"
t, err = run(src)
d = decls(t) if t else {}
check(3, t and d["a"].init.value == 3.14 and d["b"].init.value == 31
      and d["c"].init.value == 10 and d["d"].init.value == 1e-5, "литералы")

# 4. Приоритеты операций
src = "программа Т { s = 2 + x * 3; } конец"
t, err = run(src)
st = t.body[0] if t else None
ok = (st and st.kind == "Присв" and st.expr.kind == "БинОп" and st.expr.op == "+"
      and st.expr.l.kind == "Число" and st.expr.l.value == 2
      and st.expr.r.kind == "БинОп" and st.expr.r.op == "*")
check(4, ok, "2 + x * 3")

# 5. Левая ассоциативность
src = "программа Т { s = 1 - 2 - 3; } конец"
t, err = run(src)
st = t.body[0] if t else None
check(5, st and st.expr.op == "-" and st.expr.l.kind == "БинОп"
      and st.expr.l.op == "-", "1-2-3")

# 6. Скобки меняют приоритет
src = "программа Т { s = (2 + 3) * 4; } конец"
t, err = run(src)
st = t.body[0] if t else None
check(6, st and st.expr.op == "*" and st.expr.l.kind == "БинОп"
      and st.expr.l.op == "+", "(2+3)*4")

# 7. Унарные операции
src = "программа Т { s = -x + !y; } конец"
t, err = run(src)
st = t.body[0] if t else None
check(7, st and st.expr.op == "+" and st.expr.l.kind == "УнОп"
      and st.expr.l.op == "-" and st.expr.r.kind == "УнОп"
      and st.expr.r.op == "!", "унарные")

# 8. Логические операции
src = "программа Т { если x != 3 && y > 0 || 1 == 2 { печать; } } конец"
t, err = run(src)
e = t.body[0] if t else None
check(8, e and e.kind == "Если" and e.cond.op == "||", "&& выше ||")

# 9. Условный оператор
src = 'программа Т { если x < 10 { печать(x); } иначе { печать("много"); } } конец'
t, err = run(src)
e = t.body[0] if t else None
check(9, e and e.kind == "Если" and len(e.then) == 1
      and e.els is not None and len(e.els) == 1, "если/иначе")

# 10. Цикл
src = "программа Т { пока i < 5 { i += 1; } } конец"
t, err = run(src)
e = t.body[0] if t else None
check(10, e and e.kind == "Пока" and len(e.body) == 1, "пока")

# 11. Печать без скобок и со скобками
src = "программа Т { печать; печать(x); } конец"
t, err = run(src)

ok = (t and t.body[0].kind == "Печать" and t.body[0].args == []
      and t.body[1].kind == "Печать" and t.body[1].args[0].kind == "Имя")
check(11, ok, "печать; / печать(x);")

# 12. Возврат с выражением
src = "программа Т { возврат x * 2; } конец"
t, err = run(src)
check(12, t and t.body[0].kind == "Возврат"
      and t.body[0].expr.op == "*", "возврат")

# 13. Составные присваивания
src = "программа Т { s += 1; s -= 2; } конец"
t, err = run(src)
ok = t and t.body[0].op == "+=" and t.body[1].op == "-="
check(13, ok, "+= и -=")

# 14. Корректная escape-последовательность
src = 'программа Т { печать("привет\\n"); } конец'
t, err = run(src)
check(14, t and t.body[0].args[0].value == "привет\n", "escape \\n")

# 15. Неизвестный символ
src = "программа Т {\n     $\n} конец"
l, c = line_col(src, src.index("$"))
t, err = run(src)
check(15, err is not None and err.startswith("LexError")
      and f"[{l}:{c}]" in err, f"$ -> [{l}:{c}]")

# 16. Незакрытый строковый литерал
src = 'программа Т { s : строка = "абв; } конец'
t, err = run(src)
check(16, err is not None and "незакрытый" in err, "незакрытая строка")

# 17. Некорректная escape-последовательность
src = 'программа Т { s : строка = "а\\qб"; } конец'
l, c = line_col(src, src.index("\\"))
t, err = run(src)
check(17, err is not None and "escape" in err
      and f"[{l}:{c}]" in err, f"escape -> [{l}:{c}]")

# 18. Пропущенная точка с запятой
src = "программа Т {\n   x : целое = 2\n} конец"
l, c = line_col(src, src.rindex("}"))
t, err = run(src)
check(18, err is not None and err.startswith("ParseError")
      and "ожидалось ;" in err and f"[{l}:{c}]" in err, f"нет ; -> [{l}:{c}]")

print(f"итог: {OK}/{OK+FAIL}, код возврата {1 if FAIL else 0}")
sys.exit(1 if FAIL else 0)