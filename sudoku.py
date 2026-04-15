import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import time

class SudokuCSP:
    def __init__(self, board_data):
        self.variables = [(r, c) for r in range(9) for c in range(9)]
        self.neighbors = {v: self._get_neighbors(v) for v in self.variables}
        self.domains = self._init_domains(board_data)
        self.backtrack_calls = 0
        self.backtrack_failures = 0

    def _init_domains(self, board):
        domains = {}
        for r in range(9):
            for c in range(9):
                val = board[r][c]
                domains[(r, c)] = [val] if val != 0 else list(range(1, 10))
        return domains

    def _get_neighbors(self, var):
        r, c = var
        n = set()
        for i in range(9):
            if i != r: n.add((i, c))
            if i != c: n.add((r, i))
        sr, sc = (r // 3) * 3, (c // 3) * 3
        for i in range(sr, sr + 3):
            for j in range(sc, sc + 3):
                if (i, j) != var: n.add((i, j))
        return n

    def ac3(self, domains, queue=None):
        if queue is None:
            queue = [(xi, xj) for xi in self.variables for xj in self.neighbors[xi]]
        
        while queue:
            xi, xj = queue.pop(0)
            if self.revise(domains, xi, xj):
                if not domains[xi]: return False
                for xk in self.neighbors[xi]:
                    if xk != xj: queue.append((xk, xi))
        return True

    def revise(self, domains, xi, xj):
        revised = False
        for x in domains[xi][:]:
            if all(x == y for y in domains[xj]):
                domains[xi].remove(x)
                revised = True
        return revised

    def solve(self):
        if not self.ac3(self.domains):
            return None
        return self.backtrack(self.domains)

    def backtrack(self, domains):
        self.backtrack_calls += 1
        if all(len(domains[v]) == 1 for v in self.variables):
            return domains

        var = min([v for v in self.variables if len(domains[v]) > 1], key=lambda v: len(domains[v]))
        
        for value in domains[var]:
            new_domains = {v: list(d) for v, d in domains.items()}
            new_domains[var] = [value]
            
            if self.ac3(new_domains, [(xk, var) for xk in self.neighbors[var]]):
                res = self.backtrack(new_domains)
                if res: return res
        
        self.backtrack_failures += 1
        return None

class SudokuGUI:
    SAMPLE_PUZZLES = {
        'Easy': 'easy.txt',
        'Medium': 'medium.txt',
        'Hard': 'hard.txt',
        'Very Hard': 'veryhard.txt'
    }

    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku CSP Solver")
        self.root.configure(bg="#0F172A")
        self.cells = {}
        self.selected_cell = None
        self.sample_var = tk.StringVar(value='Easy')
        self._setup_ui()

    def _setup_ui(self):
        title = tk.Label(self.root, text="Sudoku Solver", font=('Inter', 24, 'bold'),
                         bg="#0F172A", fg="#E2E8F0")
        title.pack(pady=(16, 4))

        subtitle = tk.Label(self.root, text="Fill the board, load a sample, validate, then solve.",
                            font=('Inter', 11), bg="#0F172A", fg="#94A3B8")
        subtitle.pack(pady=(0, 12))

        board_container = tk.Frame(self.root, bg="#0F172A")
        board_container.pack(padx=18, pady=8)

        board_frame = tk.Frame(board_container, bg="#334155", bd=6, relief='ridge')
        board_frame.pack()

        validate_cmd = (self.root.register(self._validate_digit), '%P')

        for r in range(9):
            for c in range(9):
                padding_x = (4 if c % 3 == 0 and c != 0 else 1)
                padding_y = (4 if r % 3 == 0 and r != 0 else 1)

                entry = tk.Entry(board_frame, width=2, font=('Inter', 20, 'bold'),
                                 justify='center', bd=0, relief='flat', validate='key',
                                 validatecommand=validate_cmd, bg='#F8FAFC', fg='#0F172A', insertbackground='#0F172A')
                entry.grid(row=r, column=c, padx=(padding_x, 1), pady=(padding_y, 1), ipadx=6, ipady=8)
                entry.bind('<FocusIn>', lambda event, row=r, col=c: self.on_cell_focus(row, col))
                entry.bind('<FocusOut>', lambda event: self.on_cell_focus_out())
                entry.bind('<KeyRelease>', lambda event: self.highlight_invalid_entries())
                self.cells[(r, c)] = entry

        controls_frame = tk.Frame(self.root, bg="#0F172A")
        controls_frame.pack(pady=12)

        self.create_button(controls_frame, "Load File", self.load_file, '#0EA5E9', '#38BDF8').grid(row=0, column=0, padx=4, pady=4)
        option_menu = tk.OptionMenu(controls_frame, self.sample_var, *self.SAMPLE_PUZZLES.keys())
        option_menu.config(bg='#334155', fg='#E2E8F0', activebackground='#475569', activeforeground='white', bd=0, highlightthickness=0, padx=12, pady=8)
        option_menu['menu'].config(bg='#1E293B', fg='#E2E8F0', activebackground='#0EA5E9', activeforeground='white')
        option_menu.grid(row=0, column=1, padx=4, pady=4)
        self.create_button(controls_frame, "Load Sample", self.load_sample, '#2563EB', '#60A5FA').grid(row=0, column=2, padx=4, pady=4)
        self.create_button(controls_frame, "Validate", self.validate_puzzle, '#F59E0B', '#FBBF24').grid(row=0, column=3, padx=4, pady=4)
        self.create_button(controls_frame, "Solve", self.run_solver, '#10B981', '#34D399').grid(row=0, column=4, padx=4, pady=4)
        self.create_button(controls_frame, "Clear", self.clear_grid, '#EF4444', '#F87171').grid(row=0, column=5, padx=4, pady=4)

        self.stats_label = tk.Label(self.root, text="Ready", font=('Inter', 11, 'bold'),
                                    bg="#0F172A", fg="#38BDF8")
        self.stats_label.pack(pady=(8, 16))

    def create_button(self, parent, text, command, bg_color, hover_color):
        button = tk.Button(parent, text=text, command=command, bg=bg_color, fg='white',
                           activebackground=hover_color, activeforeground='white', bd=0,
                           font=('Inter', 10, 'bold'), padx=14, pady=9, relief='flat', cursor='hand2')
        button.bind('<Enter>', lambda event, b=button, c=hover_color: b.config(bg=c))
        button.bind('<Leave>', lambda event, b=button, c=bg_color: b.config(bg=c))
        return button

    def _validate_digit(self, value):
        return value == '' or (value.isdigit() and 1 <= int(value) <= 9)

    def _set_cell_style(self, cell, is_given=False, invalid=False):
        if invalid:
            cell.config(bg='#FECACA', fg='#B91C1C')
        elif is_given:
            cell.config(bg='#CBD5E1', fg='#0F172A')
        else:
            cell.config(bg='#F8FAFC', fg='#0F172A')

    def _reset_cell_styles(self):
        for (r, c), cell in self.cells.items():
            self._set_cell_style(cell)

    def on_cell_focus(self, row, col):
        self.selected_cell = (row, col)
        for (r, c), cell in self.cells.items():
            if (r, c) == (row, col):
                cell.config(bg='#38BDF8')
            elif r == row or c == col or (r // 3 == row // 3 and c // 3 == col // 3):
                cell.config(bg='#60A5FA')
            else:
                self._set_cell_style(cell)

    def on_cell_focus_out(self):
        self.highlight_invalid_entries()
        self.selected_cell = None

    def get_board_from_gui(self):
        board = []
        for r in range(9):
            row = []
            for c in range(9):
                val = self.cells[(r, c)].get()
                row.append(int(val) if val.isdigit() else 0)
            board.append(row)
        return board

    def update_gui_from_dict(self, solution_dict):
        for (r, c), val_list in solution_dict.items():
            cell = self.cells[(r, c)]
            cell.delete(0, tk.END)
            cell.insert(0, str(val_list[0]))
            cell.config(fg='#1D4E89', bg='#E4F1FE')

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[('Text Files', '*.txt'), ('All Files', '*.*')])
        if not path:
            return
        self._load_path(path)

    def load_sample(self):
        sample_name = self.sample_var.get()
        puzzle_file = self.SAMPLE_PUZZLES.get(sample_name)
        if not puzzle_file:
            messagebox.showwarning('Warning', 'No sample selected.')
            return
        base_path = Path(__file__).resolve().parent
        self._load_path(base_path / puzzle_file)

    def _load_path(self, path):
        try:
            with open(path, 'r') as f:
                lines = [line.strip() for line in f.readlines() if line.strip()]
                for r in range(9):
                    for c in range(9):
                        cell = self.cells[(r, c)]
                        cell.delete(0, tk.END)
                        if r < len(lines) and c < len(lines[r]):
                            val = lines[r][c]
                            if val != '0':
                                cell.insert(0, val)
                                self._set_cell_style(cell, is_given=True)
                            else:
                                self._set_cell_style(cell)
                        else:
                            self._set_cell_style(cell)
            self.stats_label.config(text=f'Loaded {Path(path).name}', fg='#2D6A4F')
        except Exception as error:
            messagebox.showerror('Error', f'Unable to load puzzle: {error}')

    def clear_grid(self):
        for cell in self.cells.values():
            cell.delete(0, tk.END)
            self._set_cell_style(cell)
        self.stats_label.config(text='Grid Cleared', fg='#2D6A4F')

    def validate_puzzle(self):
        board = self.get_board_from_gui()
        invalid_cells = self._find_invalid_entries(board)
        self.highlight_invalid_entries(invalid_cells)

        if invalid_cells:
            self.stats_label.config(text='Invalid entries found', fg='#C0392B')
            messagebox.showwarning('Validation', 'Some entries violate Sudoku rules. Highlighted in red.')
            return False

        self.stats_label.config(text='Puzzle is valid so far', fg='#27AE60')
        return True

    def _find_invalid_entries(self, board):
        invalid = set()
        for r in range(9):
            row_vals = [board[r][c] for c in range(9) if board[r][c] != 0]
            for c in range(9):
                val = board[r][c]
                if val == 0:
                    continue
                if row_vals.count(val) > 1:
                    invalid.add((r, c))

        for c in range(9):
            col_vals = [board[r][c] for r in range(9) if board[r][c] != 0]
            for r in range(9):
                val = board[r][c]
                if val == 0:
                    continue
                if col_vals.count(val) > 1:
                    invalid.add((r, c))

        for br in range(3):
            for bc in range(3):
                block = []
                for r in range(br * 3, br * 3 + 3):
                    for c in range(bc * 3, bc * 3 + 3):
                        val = board[r][c]
                        if val != 0:
                            block.append(val)
                for r in range(br * 3, br * 3 + 3):
                    for c in range(bc * 3, bc * 3 + 3):
                        val = board[r][c]
                        if val != 0 and block.count(val) > 1:
                            invalid.add((r, c))
        return invalid

    def highlight_invalid_entries(self, invalid_cells=None):
        if invalid_cells is None:
            board = self.get_board_from_gui()
            invalid_cells = self._find_invalid_entries(board)

        for (r, c), cell in self.cells.items():
            if (r, c) in invalid_cells:
                self._set_cell_style(cell, invalid=True)
            else:
                self._set_cell_style(cell)

    def run_solver(self):
        if not self.validate_puzzle():
            return

        board = self.get_board_from_gui()
        solver = SudokuCSP(board)
        
        start_time = time.time()
        solution = solver.solve()
        end_time = time.time()

        if solution:
            self.update_gui_from_dict(solution)
            status = (f'Solved in {end_time-start_time:.4f}s | '
                      f'Backtrack Calls: {solver.backtrack_calls} | '
                      f'Failures: {solver.backtrack_failures}')
            self.stats_label.config(text=status, fg='#1E8449')
        else:
            messagebox.showerror('Error', 'No solution exists for this board!')

if __name__ == "__main__":
    root = tk.Tk()
    gui = SudokuGUI(root)
    root.mainloop()