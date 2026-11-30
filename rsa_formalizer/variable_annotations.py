"""Source-only inline descriptions for authored Catala declarations."""
from __future__ import annotations

import re


POLICY = "inline_variable_comments_v1"
PROMPT = """Annotate every variable declaration in editable Catala fences with a
nonempty inline `#` comment on the declaration line, after the Catala code:
  internal adjusted_income content money # Annual income of the claimant after statutory deductions.
Describe the intended quantity or fact, including entity roles, units, and time
period when relevant, independently of the implementation. Cover inputs,
outputs, internal/context variables, conditions, structure fields, named
subscopes, and top-level constants/functions. Add comments to predeclared API
variables without changing their names or types. Do not edit fixed shared input
files such as Definitions.catala_en. A preceding comment alone does not satisfy
this requirement. Do not put concrete case answers or implementation expressions
in these descriptions; they are semantic metadata for graph matching.
Give each distinct statutory intermediate quantity a named, annotated scope
variable so it can be observed in execution traces. Ordinary arithmetic
subexpressions, local match/iterator/function-parameter bindings, and compiler
temporaries need not be promoted or separately annotated; explain their roles
in the enclosing declaration's comment when needed. Keep comments accurate
when changing code. Comments do not replace executable provision code.
"""


def split_comment(line: str) -> tuple[str, str]:
    """Split at the first # outside a quoted string (including escaped quotes)."""
    quoted = escaped = False
    for index, char in enumerate(line):
        if escaped:
            escaped = False
        elif char == "\\" and quoted:
            escaped = True
        elif char == '"':
            quoted = not quoted
        elif char == "#" and not quoted:
            return line[:index].rstrip(), line[index + 1:].strip()
    return line.rstrip(), ""


def missing_descriptions(text: str) -> list[tuple[int, str]]:
    """Check declaration headers; local expression bindings are out of scope.

    Multiline declarations carry their comment on the first declaration line.
    Scope/type names and enumeration constructors are not variable declarations.
    """
    missing = []
    for number, line in enumerate(text.splitlines(), 1):
        code, description = split_comment(line)
        header = code.strip()
        match = re.match(r"(?:input\s+output|input|output|internal|context|data)\s+(\w+)\b", header)
        if not match:
            match = re.match(r"declaration\s+(?!(?:scope|structure|enumeration)\b)(\w+)\b", header)
        if not match:
            match = re.match(r"(?!declaration\b)(\w+)\s+scope\s+", header)
        if match and not description:
            missing.append((number, match[1]))
    return missing
