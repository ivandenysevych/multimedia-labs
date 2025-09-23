import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image

# Лабораторна робота 3 — Нарізання спрайтшита

class SpriteSheetApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lab3: SpriteSheet Cutter")
        self.resizable(False, False)

        self.filename = None
        self.img = None
        self.mode = tk.StringVar(value="count")
        self.allow_clip = tk.BooleanVar(value=False)  # ігнорувати крайові залишки

        # Верхня панель: файл + інфо
        top = tk.LabelFrame(self, text="Вихідне зображення")
        top.grid(row=0, column=0, padx=10, pady=(10, 6), sticky="ew")
        tk.Button(top, text="Обрати зображення…", command=self.open_file).grid(row=0, column=0, padx=6, pady=6, sticky="w")
        self.path_lbl = tk.Label(top, text="(файл не обрано)", fg="#444", wraplength=420, justify="left")
        self.path_lbl.grid(row=0, column=1, padx=6, pady=6, sticky="w")
        self.size_lbl = tk.Label(top, text="Розмір: —×— px")
        self.size_lbl.grid(row=1, column=0, columnspan=2, padx=6, pady=(0,6), sticky="w")

        # Режим
        mode_frame = tk.LabelFrame(self, text="Режим нарізання")
        mode_frame.grid(row=1, column=0, padx=10, pady=6, sticky="ew")
        tk.Radiobutton(mode_frame, text="За кількістю (рядки × стовпці)",
                       variable=self.mode, value="count", command=self.update_mode).grid(row=0, column=0, sticky="w", padx=6, pady=(6,3))
        tk.Radiobutton(mode_frame, text="За розміром (ширина × висота, px)",
                       variable=self.mode, value="size", command=self.update_mode).grid(row=1, column=0, sticky="w", padx=6, pady=(0,6))

        # Поля: кількість
        self.frame_count = tk.Frame(mode_frame)
        tk.Label(self.frame_count, text="Рядки:").grid(row=0, column=0, padx=(6,3), pady=3, sticky="e")
        self.rows_entry = tk.Entry(self.frame_count, width=8); self.rows_entry.grid(row=0, column=1, padx=(0,6), pady=3, sticky="w"); self.rows_entry.insert(0, "4")
        tk.Label(self.frame_count, text="Стовпці:").grid(row=0, column=2, padx=(6,3), pady=3, sticky="e")
        self.cols_entry = tk.Entry(self.frame_count, width=8); self.cols_entry.grid(row=0, column=3, padx=(0,6), pady=3, sticky="w"); self.cols_entry.insert(0, "4")
        self.frame_count.grid(row=2, column=0, padx=0, pady=(0,6), sticky="w")

        # Поля: розмір
        self.frame_size = tk.Frame(mode_frame)
        tk.Label(self.frame_size, text="Ширина спрайта (px):").grid(row=0, column=0, padx=(6,3), pady=3, sticky="e")
        self.cell_w_entry = tk.Entry(self.frame_size, width=8); self.cell_w_entry.grid(row=0, column=1, padx=(0,6), pady=3, sticky="w"); self.cell_w_entry.insert(0, "64")
        tk.Label(self.frame_size, text="Висота спрайта (px):").grid(row=0, column=2, padx=(6,3), pady=3, sticky="e")
        self.cell_h_entry = tk.Entry(self.frame_size, width=8); self.cell_h_entry.grid(row=0, column=3, padx=(0,6), pady=3, sticky="w"); self.cell_h_entry.insert(0, "64")

        # Опції
        opts = tk.LabelFrame(self, text="Параметри")
        opts.grid(row=2, column=0, padx=10, pady=6, sticky="ew")
        tk.Checkbutton(opts, text="Ігнорувати крайові залишки (обрізати лише повні тайли)", variable=self.allow_clip).grid(row=0, column=0, padx=6, pady=6, sticky="w")

        # Збереження
        out = tk.Frame(self)
        out.grid(row=3, column=0, padx=10, pady=(6,10), sticky="ew")
        tk.Button(out, text="Нарізати та зберегти…", command=self.save_sprites, width=25).grid(row=0, column=0, padx=6, pady=6, sticky="w")

    def update_mode(self):
        if self.mode.get() == "count":
            self.frame_size.grid_forget()
            self.frame_count.grid(row=2, column=0, padx=0, pady=(0,6), sticky="w")
        else:
            self.frame_count.grid_forget()
            self.frame_size.grid(row=2, column=0, padx=0, pady=(0,6), sticky="w")

    def open_file(self):
        path = filedialog.askopenfilename(
            title="Виберіть зображення",
            filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.webp")]
        )
        if not path:
            return
        try:
            img = Image.open(path); img.verify()
            self.img = Image.open(path)  # відкрити знову для роботи
            self.filename = path
            self.path_lbl.config(text=path)
            self.size_lbl.config(text=f"Розмір: {self.img.width} × {self.img.height} px")
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося відкрити зображення:\n{e}")

    def _read_pos_int(self, s, name):
        try:
            v = int(s.strip())
            if v <= 0: raise ValueError
            return v
        except Exception:
            raise ValueError(f"{name}: введіть додатне ціле число")

    def save_sprites(self):
        if not self.img or not self.filename:
            messagebox.showwarning("Увага", "Спочатку оберіть зображення.")
            return

        save_dir = filedialog.askdirectory(title="Куди зберегти спрайти?")
        if not save_dir:
            return

        W, H = self.img.width, self.img.height
        try:
            if self.mode.get() == "count":
                rows = self._read_pos_int(self.rows_entry.get(), "Рядки")
                cols = self._read_pos_int(self.cols_entry.get(), "Стовпці")
                if W % cols != 0 or H % rows != 0:
                    message = (f"Зображення {W}×{H} px не ділиться на {rows}×{cols}.\n"
                               f"Порада: оберіть дільники ширини/висоти або увімкніть «Ігнорувати крайові залишки».")
                    if not self.allow_clip.get():
                        messagebox.showerror("Невірні параметри", message); return
                cell_w = W // cols
                cell_h = H // rows
            else:
                cell_w = self._read_pos_int(self.cell_w_entry.get(), "Ширина спрайта")
                cell_h = self._read_pos_int(self.cell_h_entry.get(), "Висота спрайта")
                rem_w = W % cell_w
                rem_h = H % cell_h
                if (rem_w != 0 or rem_h != 0) and not self.allow_clip.get():
                    messagebox.showerror(
                        "Невірні розміри спрайта",
                        (f"Зображення {W}×{H} px не ділиться без остачі на {cell_w}×{cell_h}.\n"
                         f"Залишки: по ширині {rem_w}px, по висоті {rem_h}px.\n"
                         f"Увімкніть «Ігнорувати крайові залишки» або змініть розмір спрайта.")
                    )
                    return

                cols = W // cell_w
                rows = H // cell_h

            # Нарізання (пропускаємо неповні тайли, якщо allow_clip)
            saved = 0
            with Image.open(self.filename) as src:
                for r in range(rows):
                    for c in range(cols):
                        x1 = c * cell_w; y1 = r * cell_h
                        x2 = x1 + cell_w; y2 = y1 + cell_h
                        if x2 > W or y2 > H:
                            # це можливо тільки коли allow_clip=True і розрахунок «за кількістю»
                            continue
                        sprite = src.crop((x1, y1, x2, y2))
                        sprite.save(os.path.join(save_dir, f"sprite_{saved:03d}.png"), format="PNG")
                        saved += 1

            skipped_w = W % (cell_w if cell_w else W)
            skipped_h = H % (cell_h if cell_h else H)
            tail_note = ""
            if self.allow_clip.get() and (skipped_w or skipped_h):
                tail_note = f"\n(Увага: краї з залишком {skipped_w}px по ширині та {skipped_h}px по висоті пропущено.)"

            messagebox.showinfo("Готово", f"Збережено {saved} спрайтів у «{save_dir}».{tail_note}")
        except ValueError as ve:
            messagebox.showerror("Помилка введення", str(ve))
        except Exception as e:
            messagebox.showerror("Помилка", f"Нарізання перервано:\n{e}")

if __name__ == "__main__":
    app = SpriteSheetApp()
    app.mainloop()
