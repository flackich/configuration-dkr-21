"""Вычисление констант и преобразование дерева в JSON-данные."""

import math

import pyparsing as pp

from src.parser import Reference, Struct, parse


class ConfigError(ValueError):
    """Некорректная конфигурация."""


def resolve_struct(node, constants):
    """Вычислить все поля словаря, проверяя уникальность имён."""
    result = {}
    for field in node.fields:
        if field.name in result:
            raise ConfigError(f"Повторное поле: {field.name}")
        result[field.name] = resolve(field.value, constants)
    return result


def resolve(node, constants):
    """Вычислить число, ссылку на константу или словарь."""
    if isinstance(node, Reference):
        if node.name not in constants:
            raise ConfigError(f"Неизвестная константа: {node.name}")
        return constants[node.name]
    if isinstance(node, Struct):
        return resolve_struct(node, constants)
    if not math.isfinite(node):
        raise ConfigError("Число выходит за допустимый диапазон")
    return node


def translate(text):
    """Разобрать программу и вернуть её итоговое JSON-значение."""
    try:
        expressions = parse(text)
    except pp.ParseBaseException as error:
        raise ConfigError(
            f"Синтаксическая ошибка: строка {error.lineno}, "
            f"столбец {error.col}. {error.msg}"
        ) from error
    constants = {}
    for declaration in expressions[:-1]:
        name = declaration.name
        if name in constants:
            raise ConfigError(f"Повторная константа: {name}")
        constants[name] = resolve(declaration.value, constants)
    return resolve(expressions[-1], constants)
