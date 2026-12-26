# ⚔️ RPG de Aprendizado

Um RPG de mesa em **Python** onde você aprende jogando: cada questão respondida
corretamente dá **XP, ouro e pontos no atributo da matéria** — e seu personagem
evolui por **rotas diferentes**, como nos animes e mangás.

## Como jogar

### No celular (versão web)

Abra `docs/index.html` no navegador do celular — ou ative o GitHub Pages
(Settings → Pages → Branch `main`, pasta `/docs`) e jogue pelo link
`https://vitor310124-gif.github.io/Rpg-aprendizado/`. O progresso fica salvo
no navegador.

### No computador (versão Python)

Requer Python 3.11+ (sem nenhuma biblioteca externa).

```bash
python -m rpg_aprendizado
```

1. Crie seu personagem e escolha uma classe.
2. Responda questões (aleatórias ou por matéria).
3. Acerto = XP + atributo + ouro. Erro = perde HP, mas ganha a explicação.
4. A cada 5 questões vem um **chefão** (questão difícil, XP bônus).
5. No **nível 5** você escolhe uma rota de evolução; no **nível 10**, a forma final.
6. O jogo salva automaticamente em `savegame.json`.

## Classes e rotas de evolução

| Classe | Afinidade (+50% XP) | Rotas (nível 5) | Forma final (nível 10) |
|---|---|---|---|
| Guerreiro da Disciplina | Matemática, Português | Berserker do Foco / Paladino da Rotina | Mestre da Fúria Serena / Guardião da Aurora |
| Mago do Conhecimento | Português, Direito, Tecnologia | Arquimago dos Editais / Necromante de Dados | Sábio da Capital / Senhor das Planilhas |
| Ladino do Brique | Finanças, Matemática, Inglês | Mestre Mercador / Sombra Negociadora | Imperador dos Eletrônicos / Fantasma do Mercado |
| Clérigo da Raiz | Hoodoo e Cartomancia, Português | Guardião Ancestral / Oráculo das Cartas | Raiz que Não Quebra / Voz do Baralho |
| Arqueiro Poliglota | Inglês, Direito | Caçador de Editais / Bardo Viajante | Flecha que Nunca Erra / Voz de Mil Estradas |

## Matérias e atributos

| Matéria | Atributo treinado |
|---|---|
| Português | Inteligência |
| Matemática | Lógica |
| Direito e Concursos | Sabedoria |
| Inglês | Carisma |
| Finanças | Prosperidade |
| Tecnologia | Agilidade |
| Hoodoo e Cartomancia | Espírito |

XP por dificuldade: fácil 10 · média 20 · difícil 35 · chefão +25 de bônus.
Questões da matéria de afinidade da classe rendem **+50% de XP**.

## Estrutura

```
rpg_aprendizado/
  questions.py   # banco de questões (matéria, dificuldade, explicação)
  game.py        # personagem, classes, rotas, XP, evolução, save/load
  cli.py         # interface de terminal estilo RPG de mesa
tests/
  test_game.py   # testes automatizados
```

## Testes

```bash
python -m unittest discover -s tests -v
```

## Ideias para evoluir

- Mais questões por matéria (o banco é só uma lista em `questions.py`)
- Loja para gastar o ouro (poções de HP, itens de atributo)
- Missões diárias e ranking de sequência
- Versão web com interface gráfica
