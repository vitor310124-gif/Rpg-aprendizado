"""Interface de terminal do RPG de Aprendizado (estilo RPG de mesa)."""

from __future__ import annotations

from pathlib import Path

from .game import CLASSES, Character, draw_question, is_boss_round
from .questions import SUBJECT_ATTRIBUTES

SAVE_FILE = Path("savegame.json")


def show_sheet(char: Character) -> None:
    print("\n" + "=" * 52)
    print(f"  {char.name} — {char.title}")
    if char.route and char.title != char.route:
        print(f"  Rota: {char.route} | Classe base: {char.class_name}")
    print(f"  Nível {char.level} | XP {char.xp}/{char.xp_to_next_level} | "
          f"HP {char.hp}/{char.max_hp} | Ouro {char.gold}")
    print(f"  Questões: {char.correct}/{char.answered} certas "
          f"({char.accuracy():.0f}%) | Sequência: {char.streak} "
          f"(recorde {char.best_streak}) | Chefões: {char.bosses_defeated}")
    print("  Atributos:")
    for attr, value in sorted(char.attributes.items(), key=lambda kv: -kv[1]):
        bar = "█" * min(value, 40)
        print(f"    {attr:<14} {value:>3} {bar}")
    print("=" * 52)


def create_character() -> Character:
    print("\n⚔️  Bem-vindo ao RPG de Aprendizado!")
    name = input("Nome do personagem: ").strip() or "Herói"
    print("\nEscolha sua classe:")
    classes = list(CLASSES)
    for i, class_name in enumerate(classes, 1):
        info = CLASSES[class_name]
        print(f"  {i}. {class_name} — {info['description']}")
        print(f"     Afinidade (+50% XP): {', '.join(info['affinity'])}")
    while True:
        choice = input("Número da classe: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(classes):
            break
        print("Escolha um número válido.")
    char = Character(name=name, class_name=classes[int(choice) - 1])
    print(f"\n✨ {char.name}, o {char.class_name}, entrou na aventura!")
    print("   No nível 5 você escolhe uma rota de evolução; no 10, a forma final.")
    return char


def choose_evolution(char: Character) -> None:
    options = char.evolution_options()
    if not options:
        return
    print("\n🌟 EVOLUÇÃO! Escolha sua rota:")
    names = list(options)
    for i, route_name in enumerate(names, 1):
        print(f"  {i}. {route_name} — {options[route_name]}")
    while True:
        choice = input("Número da rota: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(names):
            break
        print("Escolha um número válido.")
    print(char.evolve(names[int(choice) - 1]))


def play_round(char: Character, subject: str | None = None) -> None:
    boss = is_boss_round(char)
    question = draw_question(subject=subject, boss=boss)
    attr = SUBJECT_ATTRIBUTES[question.subject]
    print("\n" + ("👹 CHEFÃO! " if boss else "📜 Questão ") +
          f"[{question.subject} · dificuldade {question.difficulty} · treina {attr}]")
    print(question.text)
    for i, option in enumerate(question.options, 1):
        print(f"  {i}. {option}")
    while True:
        choice = input("Sua resposta (número): ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(question.options):
            break
        print("Digite o número de uma alternativa.")
    result = char.answer_question(question, int(choice) - 1, boss=boss)
    if result["correct"]:
        bonus = " (bônus de afinidade de classe!)" if result["affinity"] else ""
        print(f"\n✅ Correto! +{result['xp']} XP{bonus}, +{result['points']} de "
              f"{result['attribute']}, +{result['gold']} de ouro.")
        if boss:
            print("👹 Chefão derrotado!")
    else:
        print(f"\n❌ Errou. −{result['damage']} HP. "
              f"A resposta certa era: {question.options[question.answer]}")
    print(f"💡 {result['explanation']}")
    for event in result["events"]:
        print(f"🎉 {event}")
    if char.pending_evolution is not None:
        choose_evolution(char)


def main() -> None:
    print("=" * 52)
    print("  RPG DE APRENDIZADO — aprenda jogando")
    print("=" * 52)
    if SAVE_FILE.exists():
        answer = input("Save encontrado. Continuar aventura? (s/n): ").strip().lower()
        char = Character.load(SAVE_FILE) if answer == "s" else create_character()
    else:
        char = create_character()
    show_sheet(char)

    subjects = list(SUBJECT_ATTRIBUTES)
    while True:
        print("\nO que fazer?")
        print("  1. Questão aleatória")
        print("  2. Escolher matéria")
        print("  3. Ver ficha do personagem")
        print("  4. Salvar e sair")
        action = input("Escolha: ").strip()
        if action == "1":
            play_round(char)
        elif action == "2":
            for i, subject in enumerate(subjects, 1):
                print(f"  {i}. {subject} (treina {SUBJECT_ATTRIBUTES[subject]})")
            choice = input("Matéria: ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(subjects):
                play_round(char, subject=subjects[int(choice) - 1])
            else:
                print("Matéria inválida.")
        elif action == "3":
            show_sheet(char)
        elif action == "4":
            char.save(SAVE_FILE)
            print(f"\n💾 Aventura salva em {SAVE_FILE}. Até a próxima, {char.name}!")
            break
        else:
            print("Opção inválida.")
        char.save(SAVE_FILE)  # autosave a cada ação


if __name__ == "__main__":
    main()
