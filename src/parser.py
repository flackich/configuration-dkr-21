"""Грамматика входного языка на pyparsing."""

from dataclasses import dataclass

import pyparsing as pp


@dataclass(frozen=True)
class Reference:
    """Ссылка на объявленную константу."""
    name: str


@dataclass(frozen=True)
class Field:
    """Поле словаря или объявление константы."""
    name: str
    value: object


@dataclass(frozen=True)
class Struct:
    """Упорядоченная последовательность полей словаря."""
    fields: tuple


def make_grammar():
    """Построить рекурсивную грамматику всей конфигурации."""
    name = pp.Regex(r"[_a-zA-Z][_a-zA-Z0-9]*")
    number = pp.Regex(r"[+-]?\d+\.\d+(?![\w.])").set_parse_action(
        lambda tokens: float(tokens[0])
    )
    value = pp.Forward()
    reference = (
        pp.Suppress("?(") + name + pp.Suppress(")")
    ).set_parse_action(lambda tokens: Reference(tokens[0]))
    field = (name + pp.Suppress("=") + value).set_parse_action(
        lambda tokens: Field(tokens[0], tokens[1])
    )
    struct = (
        pp.Keyword("struct").suppress()
        + pp.Suppress("{")
        + pp.Optional(pp.DelimitedList(field))
        + pp.Suppress("}")
    ).set_parse_action(lambda tokens: Struct(tuple(tokens)))
    value <<= number | reference | struct
    declaration = (name + pp.Suppress(":=") + value).set_parse_action(
        lambda tokens: Field(tokens[0], tokens[1])
    )
    program = pp.ZeroOrMore(declaration) + value + pp.StringEnd()
    program.ignore(pp.Regex(r";[^\r\n]*"))
    return program


def parse(text):
    """Разобрать текст: объявления, затем одно итоговое значение."""
    return make_grammar().parse_string(text, parse_all=True).as_list()
