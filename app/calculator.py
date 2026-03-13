#!/usr/bin/env python3
import sys


def add(a: float, b: float) -> float:
    return a + b


def sub(a: float, b: float) -> float:
    return a - b


def mul(a: float, b: float) -> float:
    return a * b


def div(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("division by zero")
    return a / b


OPS = {
    "add": add,
    "sub": sub,
    "mul": mul,
    "div": div,
}


def _usage() -> str:
    return "Usage: python3 calculator.py <add|sub|mul|div> <a> <b>"


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(_usage())
        return 1

    op = argv[1]
    if op not in OPS:
        print(_usage())
        return 1

    try:
        a = float(argv[2])
        b = float(argv[3])
        result = OPS[op](a, b)
    except ValueError as exc:
        print(f"Error: {exc}")
        return 2

    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
