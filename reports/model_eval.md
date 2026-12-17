# Winner model: walk-forward evaluation

Each race is predicted by a model trained only on the races before it (features: GridPosition, DriverForm, TeamForm).

- Races scored: 42 (2025 Miami Grand Prix to 2026 Abu Dhabi Grand Prix)
- Model's favourite won: 60%
- Pole sitter won (baseline): 64%
- Mean log loss on the actual winner: 1.45

| Year | Round | Race | Winner | Model pick | Pole | P(winner) |
|---|---|---|---|---|---|---|
| 2025 | 6 | Miami Grand Prix | PIA | NOR | VER | 17% |
| 2025 | 7 | Emilia Romagna Grand Prix | VER | PIA | PIA | 11% |
| 2025 | 8 | Monaco Grand Prix | NOR | NOR | NOR | 37% |
| 2025 | 9 | Spanish Grand Prix | PIA | PIA | PIA | 35% |
| 2025 | 10 | Canadian Grand Prix | RUS | PIA | RUS | 20% |
| 2025 | 11 | Austrian Grand Prix | NOR | NOR | NOR | 37% |
| 2025 | 12 | British Grand Prix | NOR | PIA | VER | 23% |
| 2025 | 13 | Belgian Grand Prix | PIA | NOR | NOR | 32% |
| 2025 | 14 | Hungarian Grand Prix | NOR | PIA | LEC | 26% |
| 2025 | 15 | Dutch Grand Prix | PIA | PIA | PIA | 43% |
| 2025 | 16 | Italian Grand Prix | VER | NOR | VER | 14% |
| 2025 | 17 | Azerbaijan Grand Prix | VER | VER | VER | 29% |
| 2025 | 18 | Singapore Grand Prix | RUS | RUS | RUS | 29% |
| 2025 | 19 | United States Grand Prix | VER | VER | VER | 33% |
| 2025 | 20 | Mexico City Grand Prix | NOR | NOR | NOR | 40% |
| 2025 | 21 | São Paulo Grand Prix | NOR | NOR | NOR | 41% |
| 2025 | 22 | Las Vegas Grand Prix | VER | NOR | NOR | 27% |
| 2025 | 23 | Qatar Grand Prix | VER | PIA | PIA | 17% |
| 2025 | 24 | Abu Dhabi Grand Prix | VER | VER | VER | 43% |
| 2026 | 1 | Australian Grand Prix | RUS | RUS | RUS | 40% |
| 2026 | 2 | Chinese Grand Prix | ANT | ANT | ANT | 41% |
| 2026 | 3 | Japanese Grand Prix | ANT | ANT | ANT | 42% |
| 2026 | 4 | Miami Grand Prix | ANT | ANT | ANT | 45% |
| 2026 | 5 | Canadian Grand Prix | ANT | RUS | RUS | 33% |
| 2026 | 6 | Monaco Grand Prix | ANT | ANT | ANT | 57% |
| 2026 | 7 | Barcelona Grand Prix | HAM | ANT | RUS | 24% |
| 2026 | 8 | Austrian Grand Prix | RUS | RUS | RUS | 36% |
| 2026 | 9 | British Grand Prix | LEC | ANT | ANT | 15% |
| 2026 | 10 | Belgian Grand Prix | ANT | ANT | ANT | 43% |
| 2026 | 11 | Hungarian Grand Prix | NOR | NOR | NOR | 37% |
| 2026 | 12 | Dutch Grand Prix | NOR | NOR | NOR | 40% |
| 2026 | 13 | Italian Grand Prix | ANT | RUS | GAS | 0% |
| 2026 | 14 | Spanish Grand Prix | ANT | NOR | NOR | 30% |
| 2026 | 15 | Azerbaijan Grand Prix | RUS | RUS | RUS | 41% |
| 2026 | 16 | Bahrain Grand Prix in Malaysia | VER | VER | VER | 35% |
| 2026 | 17 | Singapore Grand Prix | VER | VER | VER | 41% |
| 2026 | 18 | United States Grand Prix | ANT | ANT | ANT | 41% |
| 2026 | 19 | Mexico City Grand Prix | VER | HAM | HAM | 10% |
| 2026 | 20 | Brazilian Grand Prix | NOR | ANT | NOR | 31% |
| 2026 | 21 | Las Vegas Grand Prix | VER | VER | VER | 54% |
| 2026 | 22 | Qatar Grand Prix | ANT | ANT | RUS | 31% |
| 2026 | 23 | Abu Dhabi Grand Prix | VER | ANT | HAD | 16% |
