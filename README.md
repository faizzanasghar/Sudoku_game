# Sudoku CSP Solver

A desktop Sudoku puzzle solver with an interactive Tkinter GUI.

## Features

- Enter Sudoku digits directly into the board
- Load puzzles from files or built-in sample boards
- Validate input for duplicate values in rows, columns, and 3x3 blocks
- Solve puzzles using a CSP-based AC-3 and backtracking solver
- Beautiful modern UI with interactive highlighting and hover buttons

## Included sample puzzles

- `easy.txt`
- `medium.txt`
- `hard.txt`
- `veryhard.txt`

## Usage

1. Open a terminal in this project folder.
2. Run:

   ```bash
   python sudoku.py
   ```

3. Use the GUI to:
   - load a puzzle file
   - choose a sample from the dropdown
   - validate the board
   - solve the puzzle
   - clear the board

## File format

Puzzle files should contain 9 lines, each with 9 characters:
- `1` to `9` for filled cells
- `0` for empty cells

Example:

```
004030050
609400000
005100489
000060930
300807002
026040000
453009600
000004705
090050200
```

## Requirements

- Python 3
- Tkinter (usually included with standard Python installations)

## Notes

This project is perfect for learning CSP-based Sudoku solving and building a polished Tkinter interface.
