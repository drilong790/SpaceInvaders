# Space Invaders

A Python and Pygame arcade shooter organized using MVC:

- `model.py` — game state, enemies, waves, collisions, and local score records
- `view.py` — animated backgrounds, menus, HUD, and game rendering
- `controller.py` — keyboard input and the game loop
- `audio.py` — generated menu, gameplay, and boss music and sound effects
- `main.py` — application startup

## Run

```bash
python3 -m pip install -r requirements.txt
python3 main.py
```

## Controls

- `Up` / `Down` — navigate menus
- `Enter` — confirm menu selection or save a score
- `1` / `2` / `3` — choose a ship upgrade between waves
- `Left` / `Right`, then `Enter` — browse and choose an upgrade
- `A` / `D` or `Left` / `Right` — move the ship
- `Space` — shoot
- `Esc` or `P` — pause/resume during gameplay
- `Esc` — return to the menu from secondary screens
- `R` — restart after game over (when no name has been entered)

The game has five enemy types, timed power-ups, permanent ship upgrades between
waves, ten increasingly difficult waves, bosses on waves 5 and 10, combo scoring,
and a top-ten leaderboard. High scores are
stored in `high_scores.json` beside `model.py`. Music and sound effect volumes are
adjustable in Settings.
