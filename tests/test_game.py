import tempfile
import unittest
from pathlib import Path

from rpg_aprendizado.game import CLASSES, Character, draw_question, is_boss_round
from rpg_aprendizado.questions import QUESTIONS


class TestCharacter(unittest.TestCase):
    def test_create_with_class_bonus(self):
        char = Character(name="João", class_name="Ladino do Brique")
        self.assertEqual(char.level, 1)
        self.assertEqual(char.attributes["Agilidade"], 10)

    def test_correct_answer_gives_xp_and_attribute(self):
        char = Character(name="João", class_name="Mago do Conhecimento")
        question = next(q for q in QUESTIONS if q.subject == "Português")
        before = char.attributes["Inteligência"]
        result = char.answer_question(question, question.answer)
        self.assertTrue(result["correct"])
        self.assertGreater(result["xp"], 0)
        self.assertGreater(char.attributes["Inteligência"], before)

    def test_affinity_bonus(self):
        char = Character(name="João", class_name="Clérigo da Raiz")
        question = next(q for q in QUESTIONS
                        if q.subject == "Hoodoo e Cartomancia" and q.difficulty == 1)
        result = char.answer_question(question, question.answer)
        self.assertTrue(result["affinity"])
        self.assertEqual(result["xp"], 15)  # 10 * 1.5

    def test_wrong_answer_costs_hp(self):
        char = Character(name="João", class_name="Guerreiro da Disciplina")
        question = QUESTIONS[0]
        wrong = (question.answer + 1) % len(question.options)
        result = char.answer_question(question, wrong)
        self.assertFalse(result["correct"])
        self.assertLess(char.hp, char.max_hp)
        self.assertEqual(char.streak, 0)

    def test_level_up_and_evolution_route(self):
        char = Character(name="João", class_name="Arqueiro Poliglota")
        char.gain_xp(100 + 200 + 300 + 400)  # sobe até o nível 5
        self.assertEqual(char.level, 5)
        self.assertEqual(char.pending_evolution, 5)
        options = char.evolution_options()
        self.assertEqual(set(options), {"Caçador de Editais", "Bardo Viajante"})
        message = char.evolve("Caçador de Editais")
        self.assertIn("Caçador de Editais", message)
        self.assertEqual(char.title, "Caçador de Editais")

    def test_final_form_at_level_10(self):
        char = Character(name="João", class_name="Ladino do Brique")
        char.gain_xp(sum(100 * lvl for lvl in range(1, 5)))
        char.evolve("Mestre Mercador")
        char.gain_xp(sum(100 * lvl for lvl in range(5, 10)))
        self.assertEqual(char.level, 10)
        char.evolve("Mestre Mercador")
        self.assertEqual(char.title, "Imperador dos Eletrônicos")

    def test_boss_round_every_five(self):
        char = Character(name="João", class_name="Mago do Conhecimento")
        self.assertFalse(is_boss_round(char))
        char.answered = 5
        self.assertTrue(is_boss_round(char))
        boss_q = draw_question(boss=True)
        self.assertEqual(boss_q.difficulty, 3)

    def test_save_and_load(self):
        char = Character(name="João", class_name="Clérigo da Raiz")
        char.gain_xp(50)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "save.json"
            char.save(path)
            loaded = Character.load(path)
        self.assertEqual(loaded.name, "João")
        self.assertEqual(loaded.xp, 50)
        self.assertEqual(loaded.class_name, "Clérigo da Raiz")

    def test_all_classes_have_routes(self):
        for class_name, info in CLASSES.items():
            self.assertIn(5, info["routes"], class_name)
            self.assertIn(10, info["routes"], class_name)
            self.assertEqual(len(info["routes"][5]), 2, class_name)


if __name__ == "__main__":
    unittest.main()
