#!/usr/bin/env python3
"""
Simple command-line calculator.

Usage examples:
    python calculator.py add 1 2
    python calculator.py divide 10 4 --precision 2
"""

from __future__ import annotations

import argparse
import operator
from decimal import Decimal, InvalidOperation, getcontext
from typing import Callable, Dict, List


Operation = Callable[[Decimal, Decimal], Decimal]


def decimal_binary_op(op: Operation, numbers: List[str]) -> Decimal:
    """Reduce a sequence of decimal string values with a binary operation."""
    if len(numbers) < 2:
        raise ValueError("At least two numbers are required.")

    it = iter(numbers)
    try:
        result = Decimal(next(it))
        for value in it:
            result = op(result, Decimal(value))
    except InvalidOperation as exc:
        raise ValueError(f"Invalid number provided: {exc}") from exc

    return result


def make_operations() -> Dict[str, Operation]:
    """Map operation names to callables."""
    return {
        "add": operator.add,
        "subtract": operator.sub,
        "multiply": operator.mul,
        "divide": operator.truediv,
        "power": operator.pow,
    }


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="A simple command-line calculator.")
    parser.add_argument(
        "operation",
        choices=sorted(make_operations()),
        help="The arithmetic operation to perform.",
    )
    parser.add_argument(
        "numbers",
        nargs="+",
        help="The numbers to operate on (at least two).",
    )
    parser.add_argument(
        "--precision",
        type=int,
        default=None,
        help="Optional number of decimal places to round the result to.",
    )
    return parser.parse_args(argv)


def main(argv: List[str] | None = None) -> int:
    args = parse_args(argv)
    operations = make_operations()
    op = operations[args.operation]

    if args.precision is not None:
        if args.precision < 0:
            raise ValueError("Precision must be non-negative.")
        getcontext().prec = max(getcontext().prec, args.precision + 5)

    result = decimal_binary_op(op, args.numbers)
    if args.precision is not None:
        result = result.quantize(Decimal(1).scaleb(-args.precision))
    print(result.normalize())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
