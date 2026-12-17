def disasm(compiler):
    lines = []

    for index, instr in enumerate(compiler.code):
        if instr.arg is None:
            arg = ""
        else:
            arg = f"  {instr.arg}"

        lines.append(f"{index:2d}  {instr.op:<14}{arg}")

    return "\n".join(lines)