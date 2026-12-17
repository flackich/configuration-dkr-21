"""Проверка всех конструкций и ошибок конфигурационного языка."""

import unittest

from src.translator import ConfigError, translate


class TranslatorTests(unittest.TestCase):
    """Тесты трансляции."""

    def test_signed_numbers(self):
        for text, expected in (
            ("+12.5", 12.5), ("-0.25", -0.25), ("0.0", 0.0)
        ):
            with self.subTest(text=text):
                self.assertEqual(translate(text), expected)

    def test_comments(self):
        text = "; comment\nstruct {a = 1.0, ; inline\n b = 2.0}"
        self.assertEqual(translate(text), {"a": 1.0, "b": 2.0})

    def test_names(self):
        self.assertEqual(
            translate("struct {_a2 = 1.0, B9 = 2.0}"),
            {"_a2": 1.0, "B9": 2.0}
        )

    def test_nested_struct(self):
        text = "struct {a = struct {b = struct {c = 2.5}}}"
        self.assertEqual(translate(text), {"a": {"b": {"c": 2.5}}})

    def test_empty_struct(self):
        self.assertEqual(translate("struct {}"), {})

    def test_number_constant(self):
        self.assertEqual(translate("x := -2.0 ?(x)"), -2.0)

    def test_struct_constant(self):
        text = "x := struct {a = 1.0} struct {b = ?(x)}"
        self.assertEqual(translate(text), {"b": {"a": 1.0}})

    def test_constant_chain(self):
        text = "a := 1.5 b := ?(a) c := struct {x = ?(b)} ?(c)"
        self.assertEqual(translate(text), {"x": 1.5})

    def test_unknown_constant(self):
        with self.assertRaisesRegex(ConfigError, "Неизвестная константа"):
            translate("struct {a = ?(missing)}")

    def test_forward_reference(self):
        with self.assertRaises(ConfigError):
            translate("a := ?(b) b := 1.0 ?(a)")

    def test_duplicate_constant(self):
        with self.assertRaisesRegex(ConfigError, "Повторная константа"):
            translate("a := 1.0 a := 2.0 ?(a)")

    def test_duplicate_field(self):
        with self.assertRaisesRegex(ConfigError, "Повторное поле"):
            translate("struct {a = 1.0, a = 2.0}")

    def test_bad_syntax(self):
        invalid = (
            "", "2", ".1", "1.", "1.0e3", "1.0 2.0",
            "struct {a = 1.0", "struct {a = 1.0,}",
            "struct {3name = 1.0}", "struct {a: 1.0}",
            "struct {a = 1.0 b = 2.0}", "a := 1.0", "?(a"
        )
        for text in invalid:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ConfigError, "Синтаксическая"):
                    translate(text)

    def test_error_position(self):
        with self.assertRaisesRegex(ConfigError, "строка 2, столбец"):
            translate("; comment\ninvalid")

    def test_overflow(self):
        with self.assertRaisesRegex(ConfigError, "диапазон"):
            translate("9" * 400 + ".0")
