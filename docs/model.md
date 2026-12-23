# How the winner model works

## The question

Before lights out, who is most likely to win? The comparison that matters is the pole sitter, who won 64% of the races scored here. A model has to beat that to be worth running.

## Features

Everything is known before the race starts.

| Feature | Definition | Why |
|---|---|---|
| `LogGrid` | natural log of the starting grid slot | The gap between P1 and P3 matters far more than P15 against P17. |
| `DriverForm` | the driver's average points over their previous five races, carried across seasons | Separates a driver in form from one who qualified well once. |

Two details in `src/features.py`:

- A grid slot of 0 means a pit-lane start. It is treated as starting behind the whole field (field size + 1).
- `TeamForm`, the same five-race average for the team, is built but left out of the model. Adding it made held-out predictions slightly worse (mean log loss 1.18 against 1.16).

## Model

A logistic regression on the two features, after standard scaling (`src/train_model.py`). Its raw probabilities are rescaled within each race so the field adds up to 1, since exactly one driver wins.

## Evaluation

```mermaid
flowchart LR
    r1["races 1..n-1"] -->|fit| m["model"]
    m -->|predict| rn["race n"]
    rn --> s["record pick, pole sitter,<br/>winner and P(winner)"]
    s -->|"n + 1"| r1
```

Walk-forward: each race is predicted by a model fitted only on the races before it. Scoring starts once at least five races are available, which is why the first race scored is the 2025 Miami Grand Prix. For each race the report records the model's top pick, the pole sitter, the winner and the probability the model gave the winner.

Three numbers summarize a run (`reports/model_eval.md`, rewritten by `python train_model.py`):

- how often the model's pick won
- how often the pole sitter won
- mean log loss on the actual winner, `-log P(winner)`, where lower is better

## What the result means

The model's pick was the pole sitter in every one of the 42 races, so with these features it is a calibrated version of "back the pole sitter" and nothing more. The probabilities are still useful, for example 4% for Piastri at Miami 2025 against 66% for Verstappen at Abu Dhabi 2025, but the pick never differs from the grid.

Features that could make it differ: the qualifying time gap to pole, which shows a close front row, and race pace from practice, which shows a fast car starting out of position.
