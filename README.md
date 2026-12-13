# Tic Tac Toe

Play Tic Tac Toe in the terminal with another person or against MENACE, or use the small Tkinter window to play against MENACE.

Run the commands below from the project directory with Python 3. The GUI also needs a Python installation with Tkinter.

## Terminal

```bash
python3 -m src.main
```

Choose whether to play against MENACE. For a MENACE game, the program loads its saved training state, offers optional extra training games (press Enter for none), and asks whether you want to play X or O. Enter a field number from 0 to 8 to make a move. After a game, you can play again with the same players.

## GUI

```bash
python3 -m src.gui x
```

Use `x` to play first as X or `o` to play second as O. Click an empty square to move. The **Play again** button starts a new game with the same side and MENACE instance. You can also launch the GUI directly with `python3 src/gui.py x` or `python3 src/gui.py o`.

MENACE loads `menace_state.json` from the project directory when it exists. If it does not exist, MENACE starts with a new state. Its learning is saved to that file after each game.
