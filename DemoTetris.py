import random
import tkinter as tk


CELL_SIZE = 30
BOARD_WIDTH = 10
BOARD_HEIGHT = 20
BOARD_PIXEL_WIDTH = CELL_SIZE * BOARD_WIDTH
BOARD_PIXEL_HEIGHT = CELL_SIZE * BOARD_HEIGHT

SHAPES = [
    ([[1, 1, 1, 1]], "#35c9e8"),
    ([[1, 0, 0], [1, 1, 1]], "#4169e1"),
    ([[0, 0, 1], [1, 1, 1]], "#f0a52b"),
    ([[1, 1], [1, 1]], "#f5d742"),
    ([[0, 1, 1], [1, 1, 0]], "#55c96b"),
    ([[0, 1, 0], [1, 1, 1]], "#b96be0"),
    ([[1, 1, 0], [0, 1, 1]], "#e95656"),
]


class DemoTetris:
    def __init__(self, root):
        self.root = root
        self.root.title("Tkinter Tetris")
        self.root.resizable(False, False)
        self.root.configure(bg="#171923")

        self.board_canvas = tk.Canvas(
            root,
            width=BOARD_PIXEL_WIDTH,
            height=BOARD_PIXEL_HEIGHT,
            bg="#202432",
            highlightthickness=0,
        )
        self.board_canvas.grid(row=0, column=0, rowspan=2, padx=(16, 12), pady=16)

        panel = tk.Frame(root, bg="#171923", width=170)
        panel.grid(row=0, column=1, sticky="n", padx=(4, 16), pady=20)
        panel.grid_propagate(False)

        tk.Label(
            panel, text="TETRIS", font=("Segoe UI", 22, "bold"),
            fg="#f4f4f5", bg="#171923",
        ).pack(anchor="w", pady=(0, 18))
        tk.Label(
            panel, text="SCORE", font=("Segoe UI", 10, "bold"),
            fg="#aab0c0", bg="#171923",
        ).pack(anchor="w")
        self.score_label = tk.Label(
            panel, text="0", font=("Segoe UI", 20, "bold"),
            fg="#ffffff", bg="#171923",
        )
        self.score_label.pack(anchor="w", pady=(0, 12))

        tk.Label(
            panel, text="NEXT", font=("Segoe UI", 10, "bold"),
            fg="#aab0c0", bg="#171923",
        ).pack(anchor="w")
        self.next_canvas = tk.Canvas(
            panel, width=120, height=90, bg="#202432", highlightthickness=0,
        )
        self.next_canvas.pack(anchor="w", pady=(6, 18))

        tk.Label(
            panel,
            text="← →  이동\n↓      빠르게 내리기\n↑      회전\nSpace  즉시 내리기\nP      일시정지\nR      다시 시작",
            justify="left",
            font=("Segoe UI", 10),
            fg="#c5c9d4",
            bg="#171923",
            pady=4,
        ).pack(anchor="w")

        self.root.bind("<Left>", lambda event: self.move(-1, 0))
        self.root.bind("<Right>", lambda event: self.move(1, 0))
        self.root.bind("<Down>", lambda event: self.soft_drop())
        self.root.bind("<Up>", lambda event: self.rotate())
        self.root.bind("<space>", lambda event: self.hard_drop())
        self.root.bind("<p>", lambda event: self.toggle_pause())
        self.root.bind("<P>", lambda event: self.toggle_pause())
        self.root.bind("<r>", lambda event: self.restart())
        self.root.bind("<R>", lambda event: self.restart())

        self.timer_id = None
        self.restart()

    def restart(self):
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
        self.timer_id = None
        self.board = [[None for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]
        self.score = 0
        self.paused = False
        self.game_over = False
        self.current = self.new_piece()
        self.next_piece = self.new_piece()
        self.update_score()
        self.draw()
        self.schedule_tick()

    @staticmethod
    def new_piece():
        shape, color = random.choice(SHAPES)
        return {
            "shape": [row[:] for row in shape],
            "color": color,
            "x": BOARD_WIDTH // 2 - len(shape[0]) // 2,
            "y": 0,
        }

    def schedule_tick(self):
        if not self.paused and not self.game_over:
            delay = max(100, 550 - (self.score // 500) * 35)
            self.timer_id = self.root.after(delay, self.tick)

    def tick(self):
        self.timer_id = None
        if not self.move(0, 1):
            self.lock_piece()
        self.schedule_tick()

    def can_place(self, shape, x, y):
        for row_index, row in enumerate(shape):
            for col_index, cell in enumerate(row):
                if not cell:
                    continue
                board_x = x + col_index
                board_y = y + row_index
                if board_x < 0 or board_x >= BOARD_WIDTH or board_y >= BOARD_HEIGHT:
                    return False
                if board_y >= 0 and self.board[board_y][board_x] is not None:
                    return False
        return True

    def move(self, dx, dy):
        if self.paused or self.game_over:
            return False
        new_x = self.current["x"] + dx
        new_y = self.current["y"] + dy
        if self.can_place(self.current["shape"], new_x, new_y):
            self.current["x"] = new_x
            self.current["y"] = new_y
            self.draw()
            return True
        return False

    def soft_drop(self):
        if self.paused or self.game_over:
            return "break"
        if self.move(0, 1):
            self.score += 1
            self.update_score()
        else:
            self.lock_piece()
        return "break"

    def hard_drop(self):
        if self.paused or self.game_over:
            return "break"
        distance = 0
        while self.can_place(
            self.current["shape"], self.current["x"], self.current["y"] + 1
        ):
            self.current["y"] += 1
            distance += 1
        self.score += distance * 2
        self.update_score()
        self.lock_piece()
        return "break"

    def rotate(self):
        if self.paused or self.game_over:
            return "break"
        shape = self.current["shape"]
        rotated = [list(row) for row in zip(*shape[::-1])]
        for offset in (0, -1, 1, -2, 2):
            if self.can_place(rotated, self.current["x"] + offset, self.current["y"]):
                self.current["shape"] = rotated
                self.current["x"] += offset
                self.draw()
                break
        return "break"

    def lock_piece(self):
        shape = self.current["shape"]
        for row_index, row in enumerate(shape):
            for col_index, cell in enumerate(row):
                if cell:
                    board_x = self.current["x"] + col_index
                    board_y = self.current["y"] + row_index
                    if board_y < 0:
                        self.end_game()
                        return
                    self.board[board_y][board_x] = self.current["color"]

        cleared = 0
        remaining = []
        for row in self.board:
            if all(cell is not None for cell in row):
                cleared += 1
            else:
                remaining.append(row)
        for _ in range(cleared):
            remaining.insert(0, [None for _ in range(BOARD_WIDTH)])
        self.board = remaining
        self.score += (0, 100, 300, 500, 800)[cleared]
        self.update_score()

        self.current = self.next_piece
        self.next_piece = self.new_piece()
        if not self.can_place(
            self.current["shape"], self.current["x"], self.current["y"]
        ):
            self.end_game()
        else:
            self.draw()

    def toggle_pause(self):
        if self.game_over:
            return "break"
        self.paused = not self.paused
        if self.paused:
            if self.timer_id is not None:
                self.root.after_cancel(self.timer_id)
                self.timer_id = None
            self.draw()
        else:
            self.draw()
            self.schedule_tick()
        return "break"

    def end_game(self):
        self.game_over = True
        self.draw()

    def update_score(self):
        self.score_label.config(text=str(self.score))

    def draw_cell(self, canvas, x, y, color, size=CELL_SIZE, padding=1):
        canvas.create_rectangle(
            x * size + padding,
            y * size + padding,
            (x + 1) * size - padding,
            (y + 1) * size - padding,
            fill=color,
            outline="",
        )

    def draw(self):
        self.board_canvas.delete("all")
        for y, row in enumerate(self.board):
            for x, color in enumerate(row):
                if color:
                    self.draw_cell(self.board_canvas, x, y, color)

        if not self.game_over:
            shape = self.current["shape"]
            for row_index, row in enumerate(shape):
                for col_index, cell in enumerate(row):
                    if cell:
                        x = self.current["x"] + col_index
                        y = self.current["y"] + row_index
                        if y >= 0:
                            self.draw_cell(self.board_canvas, x, y, self.current["color"])

        self.next_canvas.delete("all")
        shape = self.next_piece["shape"]
        preview_size = 22
        offset_x = (120 - len(shape[0]) * preview_size) // 2
        offset_y = (90 - len(shape) * preview_size) // 2
        for row_index, row in enumerate(shape):
            for col_index, cell in enumerate(row):
                if cell:
                    x = offset_x + col_index * preview_size
                    y = offset_y + row_index * preview_size
                    self.next_canvas.create_rectangle(
                        x + 1, y + 1, x + preview_size - 1, y + preview_size - 1,
                        fill=self.next_piece["color"], outline="",
                    )

        if self.paused or self.game_over:
            message = "일시정지" if self.paused else "게임 종료\nR 키로 다시 시작"
            self.board_canvas.create_rectangle(
                20, BOARD_PIXEL_HEIGHT // 2 - 38,
                BOARD_PIXEL_WIDTH - 20, BOARD_PIXEL_HEIGHT // 2 + 38,
                fill="#171923", outline="#555b6e",
            )
            self.board_canvas.create_text(
                BOARD_PIXEL_WIDTH // 2, BOARD_PIXEL_HEIGHT // 2,
                text=message, fill="white", font=("Segoe UI", 16, "bold"),
                justify="center",
            )


def main():
    root = tk.Tk()
    DemoTetris(root)
    root.mainloop()


if __name__ == "__main__":
    main()
