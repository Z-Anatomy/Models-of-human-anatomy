"""Run from the project root with python -m unittest discover -s translations."""
import unittest

from prepare import VI, extend_table, read_terms


class VietnameseTableTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.terms, cls.refs = read_terms()

    def test_glossary(self):
        self.assertEqual(len(self.terms), 7298)
        self.assertEqual(len(self.refs), 666)
        self.assertEqual(self.terms["Clavicle"][VI], "Xương đòn")
        self.assertNotIn("Clavicle", self.refs)
        self.assertEqual(self.terms["Trapezoid bone"][VI], "Xương thê")
        self.assertIn("Trapezoid bone", self.refs)
        self.assertIn("Opening of vestibular canal", self.refs)
        self.assertNotIn("Temporal line", self.refs)

    def test_same_translation_different_references(self):
        source = "NAVID;English\n1;Spine\n2;Vertebral column"
        output, notes, _ = extend_table(source, self.terms, self.refs)
        self.assertEqual(notes, {"Spine": "Spine"})
        self.assertEqual(output.splitlines(), [
            "NAVID;English;Tiếng Việt", "1;Spine;Cột sống", "2;Vertebral column;Cột sống"
        ])

    def test_navid_is_not_a_ta2_id(self):
        source = "NAVID;Français;English;Latin\n1;Singe;Ape;simiae\n394;Oreille;Ear;Auris"
        output, notes, matches = extend_table(source, self.terms, self.refs)
        self.assertEqual(output.splitlines(), [
            "NAVID;Français;English;Latin;Tiếng Việt",
            "1;Singe;Ape;simiae;Ape",
            "394;Oreille;Ear;Auris;Tai",
        ])
        self.assertEqual((notes, matches), ({}, 1))

    def test_legacy_table(self):
        line = "Carotid siphon;Sipho carotidis;Siphon carotidien;Sifón carotídeo;Sifão carotídeo"
        source = "English;Latin;Français;Español;Portugues\n" + line
        table, notes, _ = extend_table(source, self.terms, self.refs)
        header, first, *others = table.splitlines()
        self.assertEqual(header, "NAVID;English;Latin;Français;Español;Portugues;Tiếng Việt")
        self.assertEqual(first, "Carotid siphon;" + line + ";" + self.terms["Carotid syphon"][VI])
        self.assertEqual(notes["Carotid siphon"], "Carotid syphon")
        self.assertEqual(set(notes.values()), self.refs)
        self.assertEqual(len(others), len(self.terms))

    def test_protect_existing_translations_and_invalid_input(self):
        for text in (
            "NAVID;English;Tiếng Việt\n1;Ear;Tai",
            "NAVID;English;Vietnamese\n1;Ear;Edited",
            "NAVID;English\n1;Ear\n1;Head",
            "NAVID;English\n1;Ear;Extra",
            "NAVID;English\n1;Unknown",
            "NAVID;Latin\n1;Auris",
            "",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                extend_table(text, self.terms, self.refs)


if __name__ == "__main__":
    unittest.main()
