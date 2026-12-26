"""Núcleo do RPG de Aprendizado: personagem, classes, evolução e XP."""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .questions import QUESTIONS, SUBJECT_ATTRIBUTES, Question

XP_BY_DIFFICULTY = {1: 10, 2: 20, 3: 35}
BOSS_XP_BONUS = 25

# Cada classe tem afinidade com matérias (bônus de XP) e duas rotas de
# evolução no nível 5, que se aprofundam no nível 10 — como nos animes,
# a escolha muda o título e o atributo dominante.
CLASSES: dict[str, dict] = {
    "Guerreiro da Disciplina": {
        "description": "Treino, rotina e constância. Vence pelo corpo e pela palavra dada.",
        "affinity": ["Matemática", "Português"],
        "attribute": "Vigor",
        "routes": {
            5: {
                "Berserker do Foco": "Fúria canalizada em estudo profundo e treino pesado.",
                "Paladino da Rotina": "Escudo da constância: protege a rotina todos os dias.",
            },
            10: {
                "Berserker do Foco": "Mestre da Fúria Serena",
                "Paladino da Rotina": "Guardião da Aurora",
            },
        },
    },
    "Mago do Conhecimento": {
        "description": "Estudo e estratégia. Cada livro é um grimório, cada questão um feitiço.",
        "affinity": ["Português", "Direito e Concursos", "Tecnologia"],
        "attribute": "Inteligência",
        "routes": {
            5: {
                "Arquimago dos Editais": "Domina bancas, leis e interpretação como magia antiga.",
                "Necromante de Dados": "Ressuscita números mortos e os transforma em decisão.",
            },
            10: {
                "Arquimago dos Editais": "Sábio da Capital",
                "Necromante de Dados": "Senhor das Planilhas",
            },
        },
    },
    "Ladino do Brique": {
        "description": "Olho de mercador e lábia afiada. Compra bem, vende melhor, lucra limpo.",
        "affinity": ["Finanças", "Matemática", "Inglês"],
        "attribute": "Agilidade",
        "routes": {
            5: {
                "Mestre Mercador": "Caminho do CNPJ: fornecedores, margem e escala.",
                "Sombra Negociadora": "Fecha qualquer negócio no silêncio e no timing certo.",
            },
            10: {
                "Mestre Mercador": "Imperador dos Eletrônicos",
                "Sombra Negociadora": "Fantasma do Mercado",
            },
        },
    },
    "Clérigo da Raiz": {
        "description": "Hoodoo, cartomancia e proteção. Raiz forte não teme tempestade.",
        "affinity": ["Hoodoo e Cartomancia", "Português"],
        "attribute": "Espírito",
        "routes": {
            5: {
                "Guardião Ancestral": "Proteção, limpeza e casa pacífica como missão.",
                "Oráculo das Cartas": "Lê o destino nas cartas e aconselha com verdade.",
            },
            10: {
                "Guardião Ancestral": "Raiz que Não Quebra",
                "Oráculo das Cartas": "Voz do Baralho",
            },
        },
    },
    "Arqueiro Poliglota": {
        "description": "Precisão e línguas. Mira no alvo distante: concurso, inglês, mundo.",
        "affinity": ["Inglês", "Direito e Concursos"],
        "attribute": "Precisão",
        "routes": {
            5: {
                "Caçador de Editais": "Uma flecha, uma vaga: foco total no concurso.",
                "Bardo Viajante": "Inglês fluente e histórias de todas as culturas.",
            },
            10: {
                "Caçador de Editais": "Flecha que Nunca Erra",
                "Bardo Viajante": "Voz de Mil Estradas",
            },
        },
    },
}

EVOLUTION_LEVELS = (5, 10)


@dataclass
class Character:
    name: str
    class_name: str
    level: int = 1
    xp: int = 0
    hp: int = 100
    max_hp: int = 100
    gold: int = 0
    route: str | None = None
    title: str | None = None
    attributes: dict[str, int] = field(default_factory=dict)
    answered: int = 0
    correct: int = 0
    streak: int = 0
    best_streak: int = 0
    bosses_defeated: int = 0
    pending_evolution: int | None = None

    def __post_init__(self) -> None:
        if not self.attributes:
            base = {attr: 5 for attr in SUBJECT_ATTRIBUTES.values()}
            base.update({"Vigor": 5, "Precisão": 5})
            main = CLASSES[self.class_name]["attribute"]
            base[main] = base.get(main, 5) + 5
            self.attributes = base
        if self.title is None:
            self.title = self.class_name

    @property
    def xp_to_next_level(self) -> int:
        return 100 * self.level

    def gain_xp(self, amount: int) -> list[str]:
        """Adiciona XP, sobe de nível e marca evolução pendente. Retorna eventos."""
        events: list[str] = []
        self.xp += amount
        while self.xp >= self.xp_to_next_level:
            self.xp -= self.xp_to_next_level
            self.level += 1
            self.max_hp += 10
            self.hp = self.max_hp
            events.append(f"LEVEL UP! Você alcançou o nível {self.level}. HP restaurado.")
            if self.level in EVOLUTION_LEVELS:
                self.pending_evolution = self.level
                events.append(
                    f"EVOLUÇÃO DISPONÍVEL no nível {self.level}: escolha sua rota!"
                )
        return events

    def evolution_options(self) -> dict[str, str]:
        if self.pending_evolution is None:
            return {}
        routes = CLASSES[self.class_name]["routes"][self.pending_evolution]
        if self.pending_evolution == 10 and self.route in routes:
            return {self.route: routes[self.route]}
        return routes

    def evolve(self, choice: str) -> str:
        options = self.evolution_options()
        if choice not in options:
            raise ValueError(f"Rota inválida: {choice}. Opções: {list(options)}")
        level = self.pending_evolution
        self.pending_evolution = None
        if level == 5:
            self.route = choice
            self.title = choice
            main = CLASSES[self.class_name]["attribute"]
            self.attributes[main] += 10
            return f"Você evoluiu para {choice}! +10 de {main}."
        self.title = options[choice]
        main = CLASSES[self.class_name]["attribute"]
        self.attributes[main] += 20
        return f"Forma final alcançada: {self.title}! +20 de {main}."

    def answer_question(self, question: Question, choice: int, boss: bool = False) -> dict:
        """Resolve uma questão e devolve o resultado completo da rodada."""
        self.answered += 1
        attribute = SUBJECT_ATTRIBUTES[question.subject]
        if choice == question.answer:
            self.correct += 1
            self.streak += 1
            self.best_streak = max(self.best_streak, self.streak)
            xp = XP_BY_DIFFICULTY[question.difficulty]
            affinity = question.subject in CLASSES[self.class_name]["affinity"]
            if affinity:
                xp = round(xp * 1.5)
            if boss:
                xp += BOSS_XP_BONUS
                self.bosses_defeated += 1
            points = question.difficulty
            self.attributes[attribute] = self.attributes.get(attribute, 5) + points
            gold = xp // 2
            self.gold += gold
            events = self.gain_xp(xp)
            return {
                "correct": True, "xp": xp, "gold": gold, "attribute": attribute,
                "points": points, "affinity": affinity, "boss": boss,
                "explanation": question.explanation, "events": events,
            }
        self.streak = 0
        damage = 5 * question.difficulty
        self.hp = max(1, self.hp - damage)
        return {
            "correct": False, "xp": 0, "gold": 0, "attribute": attribute,
            "points": 0, "affinity": False, "boss": boss, "damage": damage,
            "explanation": question.explanation, "events": [],
        }

    def accuracy(self) -> float:
        return (self.correct / self.answered * 100) if self.answered else 0.0

    def save(self, path: Path) -> None:
        path.write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2),
                        encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "Character":
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(**data)


def draw_question(subject: str | None = None, boss: bool = False,
                  rng: random.Random | None = None) -> Question:
    rng = rng or random
    pool = [q for q in QUESTIONS if subject is None or q.subject == subject]
    if boss:
        hard = [q for q in pool if q.difficulty == 3]
        pool = hard or pool
    return rng.choice(pool)


def is_boss_round(character: Character) -> bool:
    """A cada 5 questões respondidas, a próxima é um chefão (dificuldade 3)."""
    return character.answered > 0 and character.answered % 5 == 0
