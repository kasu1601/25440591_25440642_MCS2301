
"""MiniLang command-line entry point.

    python minilang.py run FILE --scope=static
    python minilang.py run FILE --scope=dynamic
    python minilang.py ast FILE
    python minilang.py check FILE
"""

import sys

from minilang_kit import variant
from minilang_kit.errors import MiniLangError
from minilang_kit.parser import parse
from minilang_kit.typechecker import check

USAGE = (
    "usage: python minilang.py "
    "(run FILE --scope=static|dynamic"
    " | ast FILE | check FILE)"
)


def main(argv: list[str]) -> int:

    if len(argv) < 2 or argv[0] not in (
        "run", "ast", "check"
    ):
        print(USAGE)
        return 2

    command, path = argv[0], argv[1]

    scope = "static"

    for arg in argv[2:]:
        if arg.startswith("--scope="):
            scope = arg.split("=", 1)[1]

    if scope not in ("static", "dynamic"):
        print(USAGE)
        return 2

    try:
        var = variant.current()

        with open(path, encoding="utf-8") as f:
            source = f.read()

    except (OSError, ValueError) as e:
        print(f"CONFIG ERROR: {e}")
        return 2

    try:

        tree = parse(source, var)

        if command == "ast":

            print(tree.sexp())

        elif command == "check":

            check(tree)
            print("OK")

        else:

            check(tree)

            # Task 4 interpreter is imported only when needed.
            try:
                from minilang_kit.interpreter import (
                    evaluate, format_value
                )

            except ModuleNotFoundError as e:

                if e.name != "minilang_kit.interpreter":
                    raise

                print(
                    "CONFIG ERROR: "
                    "Task 4 interpreter is not available"
                )
                return 2

            print(
                format_value(
                    evaluate(tree, {}, scope)
                )
            )

    except MiniLangError as e:

        print(e)
        return 1

    except RecursionError:

        print(
            "RUNTIME ERROR: expression nested too deeply"
        )
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
