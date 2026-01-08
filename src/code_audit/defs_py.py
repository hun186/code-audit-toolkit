from __future__ import annotations

import ast
from typing import Tuple

class PyDefCounter(ast.NodeVisitor):
    def __init__(self) -> None:
        self.functions = 0
        self.classes = 0
        self.top_level_functions = 0
        self.methods = 0
        self.async_functions = 0
        self._class_depth = 0
        self._func_depth = 0

    def visit_ClassDef(self, node: ast.ClassDef):
        self.classes += 1
        self._class_depth += 1
        self.generic_visit(node)
        self._class_depth -= 1

    def visit_FunctionDef(self, node: ast.FunctionDef):
        self.functions += 1
        if self._class_depth > 0:
            self.methods += 1
        elif self._func_depth == 0:
            self.top_level_functions += 1
        self._func_depth += 1
        self.generic_visit(node)
        self._func_depth -= 1

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self.functions += 1
        self.async_functions += 1
        if self._class_depth > 0:
            self.methods += 1
        elif self._func_depth == 0:
            self.top_level_functions += 1
        self._func_depth += 1
        self.generic_visit(node)
        self._func_depth -= 1


def count_defs_python(text: str) -> Tuple[int, int, int, int, int]:
    """
    回傳：functions, classes, top_level_functions, methods, async_functions
    """
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return 0, 0, 0, 0, 0
    v = PyDefCounter()
    v.visit(tree)
    return v.functions, v.classes, v.top_level_functions, v.methods, v.async_functions
