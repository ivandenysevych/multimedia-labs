# -*- coding: utf-8 -*-
# Лабораторна №2 (спрощено + зручності)
#   Завдання 1: Галерея (pack, кнопки "Назад/Вперед", циклічний перехід; автопошук зображень)
#   Завдання 2: Редактор (ліва панель = зображення, права = кнопки/повзунки; збереження, скидання, "заводські")

import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageOps, ImageFilter, ImageEnhance
import glob, os
from pathlib import Path

# ----------------- Допоміжне -----------------
def open_image_simple(path, size=(900, 560)):
    """Відкрити зображення з диска і привести до RGB та фіксованого прев'ю."""
    img = Image.open(path)
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGB")
    return img.resize(size, Image.LANCZOS)

def list_images_in_dir():
    """Повертає список зображень у поточній теці та підтеці images/."""
    exts = ("*.png", "*.jpg", "*.jpeg", "*.bmp", "*.webp", "*.gif")
    files = []
    for ext in exts:
        files.extend(glob.glob(ext))
    if os.path.isdir("images"):
        for ext in exts:
            files.extend(glob.glob(os.path.join("images", ext)))
    return files

# ============== Завдання 1: Галерея ==============
def open_gallery():
    win = tk.Toplevel(root)
    win.title("Галерея зображень (простий лейаут)")
    win.geometry("720x560")

    gallery_files = list_images_in_dir()
    if not gallery_files:
        messagebox.showinfo("Галерея", "У папці не знайдено зображень. Оберіть файли вручну.")
        sel = filedialog.askopenfilenames(
            title="Виберіть зображення",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.webp *.gif")]
        )
        gallery_files = list(sel)

    if not gallery_files:
        messagebox.showerror("Галерея", "Немає що показувати — додайте зображення у папку.")
        win.destroy()
        return

    state = {"index": 0, "photo": None}
    lbl = tk.Label(win, bg="black")
    lbl.pack(side="top", pady=8, padx=8, fill="both", expand=True)

    def show(i, repaint_only=False):
        if not repaint_only:
            state["index"] = i % len(gallery_files)
        # під поточний розмір лейбла
        w = max(100, lbl.winfo_width() or 680)
        h = max(100, lbl.winfo_height() or 420)
        img = Image.open(gallery_files[state["index"]])
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")
        img = img.copy()
        img.thumbnail((w, h), Image.LANCZOS)
        state["photo"] = ImageTk.PhotoImage(img)
        lbl.config(image=state["photo"])

    def prev_img(): show(state["index"] - 1)
    def next_img(): show(state["index"] + 1)

    bottom = tk.Frame(win)
    bottom.pack(side="bottom", fill="x", pady=10, padx=8)

    tk.Button(bottom, text="Назад", command=prev_img).pack(side="left", padx=10)
    tk.Button(bottom, text="Вперед", command=next_img).pack(side="right", padx=10)

    # Перемальовуватись при зміні розміру
    win.bind("<Configure>", lambda e: show(state["index"], repaint_only=True))
    show(0)

# ============== Завдання 2: Редактор ==============
def open_editor():
    win = tk.Toplevel(root)
    win.title("Обробка зображень — розширений режим")
    win.geometry("1180x700")

    # «Заводський» шлях: якщо файлу нема — запропонуємо вибрати
    FACTORY_PATH = Path("MainBefore.jpg")
    if not FACTORY_PATH.exists():
        messagebox.showinfo("Редактор", "Файл MainBefore.jpg не знайдено. Оберіть початкове зображення.")
        sel = filedialog.askopenfilename(
            title="Відкрити зображення",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.webp *.gif"), ("All files", "*.*")]
        )
        if not sel:
            messagebox.showerror("Редактор", "Не вибрано файл. Редактор закрито.")
            win.destroy()
            return
        FACTORY_PATH = Path(sel)

    def load_factory_image():
        """Перечитати «заводський» оригінал із диска й привести до розміру прев'ю."""
        return open_image_simple(FACTORY_PATH, size=(900, 560))

    # Стан зображення
    original = load_factory_image()     # «заводське» прев’ю
    current_base = original.copy()      # база для застосованих змін
    preview = {"img": current_base.copy(), "photo": None}

    # Лейаути
    left = tk.Frame(win, bg="white"); left.pack(side="left", fill="both", expand=True)
    right = tk.Frame(win, bg="#f0f0f0", width=280); right.pack(side="right", fill="y")

    img_lbl = tk.Label(left, bg="white")
    img_lbl.pack(expand=True, fill="both")

    def repaint():
        preview["photo"] = ImageTk.PhotoImage(preview["img"])
        img_lbl.config(image=preview["photo"])

    def set_from(img):
        preview["img"] = img
        repaint()

    def reset_to_base():
        set_from(current_base.copy())

    def commit_changes():
        nonlocal current_base
        current_base = preview["img"].copy()
        repaint()

    # ------------------------
    # Блок: повзунки (яскравість/контраст/насиченість/різкість)
    # ------------------------
    section1 = tk.LabelFrame(right, text="Корекція (повзунки)", bg="#f0f0f0")
    section1.pack(fill="x", padx=8, pady=(10, 6))

    def _slider_row(parent, text, frm, to, init):
        tk.Label(parent, text=text, bg="#f0f0f0").pack(anchor="w", padx=8)
        var = tk.DoubleVar(value=init)
        s = tk.Scale(parent, variable=var, from_=frm, to=to, orient="horizontal", resolution=0.05, bg="#f0f0f0")
        s.pack(fill="x", padx=8, pady=2)
        return var

    br_v = _slider_row(section1, "Яскравість", 0.1, 2.5, 1.0)
    ct_v = _slider_row(section1, "Контраст", 0.1, 2.5, 1.0)
    cl_v = _slider_row(section1, "Насиченість (Color)", 0.0, 2.5, 1.0)
    sh_v = _slider_row(section1, "Різкість (Sharpness)", 0.0, 4.0, 1.0)

    def apply_sliders_preview():
        img = current_base.copy()
        img = ImageEnhance.Brightness(img).enhance(br_v.get())
        img = ImageEnhance.Contrast(img).enhance(ct_v.get())
        img = ImageEnhance.Color(img).enhance(cl_v.get())
        img = ImageEnhance.Sharpness(img).enhance(sh_v.get())
        set_from(img)

    def sliders_reset():
        br_v.set(1.0); ct_v.set(1.0); cl_v.set(1.0); sh_v.set(1.0)
        reset_to_base()

    btns1 = tk.Frame(section1, bg="#f0f0f0"); btns1.pack(fill="x", padx=8, pady=(4,8))
    tk.Button(btns1, text="Перегляд", command=apply_sliders_preview).pack(side="left", expand=True, fill="x", padx=2)
    tk.Button(btns1, text="Застосувати", command=lambda:(apply_sliders_preview(), commit_changes())).pack(side="left", expand=True, fill="x", padx=2)
    tk.Button(btns1, text="Скинути", command=sliders_reset).pack(side="left", expand=True, fill="x", padx=2)

    # ------------------------
    # Геометрія
    # ------------------------
    section2 = tk.LabelFrame(right, text="Геометрія", bg="#f0f0f0")
    section2.pack(fill="x", padx=8, pady=6)

    def apply_commit(func):
        set_from(func(preview["img"]))
        commit_changes()

    tk.Button(section2, text="⟲ Повернути 90°", command=lambda: apply_commit(lambda im: im.rotate(90, expand=True))).pack(fill="x", padx=8, pady=2)
    tk.Button(section2, text="⟳ Повернути -90°", command=lambda: apply_commit(lambda im: im.rotate(-90, expand=True))).pack(fill="x", padx=8, pady=2)
    tk.Button(section2, text="↔ Дзеркало (гор.)", command=lambda: apply_commit(ImageOps.mirror)).pack(fill="x", padx=8, pady=2)
    tk.Button(section2, text="↕ Дзеркало (верт.)", command=lambda: apply_commit(ImageOps.flip)).pack(fill="x", padx=8, pady=2)

    section2b = tk.LabelFrame(right, text="Масштаб", bg="#f0f0f0")
    section2b.pack(fill="x", padx=8, pady=6)

    def scale_by(factor):
        w, h = preview["img"].size
        new = preview["img"].resize((max(1,int(w*factor)), max(1,int(h*factor))), Image.LANCZOS)
        set_from(new); commit_changes()

    tk.Button(section2b, text="Зменшити ×0.5", command=lambda: scale_by(0.5)).pack(fill="x", padx=8, pady=2)
    tk.Button(section2b, text="Збільшити ×1.5", command=lambda: scale_by(1.5)).pack(fill="x", padx=8, pady=2)

    section2c = tk.LabelFrame(right, text="Обрізка", bg="#f0f0f0")
    section2c.pack(fill="x", padx=8, pady=6)

    def crop_center_80():
        w, h = preview["img"].size
        cw, ch = int(w*0.8), int(h*0.8)
        l = (w-cw)//2; t = (h-ch)//2
        r = l + cw; b = t + ch
        set_from(preview["img"].crop((l,t,r,b))); commit_changes()

    tk.Button(section2c, text="Центр 80%", command=crop_center_80).pack(fill="x", padx=8, pady=2)

    # ------------------------
    # Фільтри
    # ------------------------
    section3 = tk.LabelFrame(right, text="Фільтри", bg="#f0f0f0")
    section3.pack(fill="x", padx=8, pady=6)

    def filter_commit(f):
        set_from(f(preview["img"])); commit_changes()

    tk.Button(section3, text="Blur (слабкий)", command=lambda: filter_commit(lambda im: im.filter(ImageFilter.GaussianBlur(2)))).pack(fill="x", padx=8, pady=2)
    tk.Button(section3, text="Blur (сильний)", command=lambda: filter_commit(lambda im: im.filter(ImageFilter.GaussianBlur(6)))).pack(fill="x", padx=8, pady=2)
    tk.Button(section3, text="Інверсія кольорів", command=lambda: filter_commit(lambda im: ImageOps.invert(im.convert("RGB")))).pack(fill="x", padx=8, pady=2)
    tk.Button(section3, text="Grayscale", command=lambda: filter_commit(lambda im: ImageOps.grayscale(im).convert("RGB"))).pack(fill="x", padx=8, pady=2)
    tk.Button(section3, text="Автоконтраст", command=lambda: filter_commit(lambda im: ImageOps.autocontrast(im, cutoff=1))).pack(fill="x", padx=8, pady=2)
    tk.Button(section3, text="Equalize", command=lambda: filter_commit(lambda im: ImageOps.equalize(im.convert("RGB")))).pack(fill="x", padx=8, pady=2)
    tk.Button(section3, text="Find Edges", command=lambda: filter_commit(lambda im: im.filter(ImageFilter.FIND_EDGES))).pack(fill="x", padx=8, pady=2)
    tk.Button(section3, text="Emboss", command=lambda: filter_commit(lambda im: im.filter(ImageFilter.EMBOSS))).pack(fill="x", padx=8, pady=2)
    tk.Button(section3, text="Contour", command=lambda: filter_commit(lambda im: im.filter(ImageFilter.CONTOUR))).pack(fill="x", padx=8, pady=2)
    tk.Button(section3, text="Posterize (4)", command=lambda: filter_commit(lambda im: ImageOps.posterize(im.convert("RGB"), bits=4))).pack(fill="x", padx=8, pady=2)
    tk.Button(section3, text="Solarize (128)", command=lambda: filter_commit(lambda im: ImageOps.solarize(im.convert("RGB"), threshold=128))).pack(fill="x", padx=8, pady=2)

    def sepia_apply(im):
        img = im.convert("RGB")
        px = img.load()
        w, h = img.size
        for y in range(h):
            for x in range(w):
                r, g, b = px[x, y]
                tr = int(0.393*r + 0.769*g + 0.189*b)
                tg = int(0.349*r + 0.686*g + 0.168*b)
                tb = int(0.272*r + 0.534*g + 0.131*b)
                px[x, y] = (min(tr,255), min(tg,255), min(tb,255))
        return img

    tk.Button(section3, text="Sepia", command=lambda: filter_commit(sepia_apply)).pack(fill="x", padx=8, pady=2)

    # ------------------------
    # Збереження / Скидання
    # ------------------------
    section4 = tk.LabelFrame(right, text="Файл", bg="#f0f0f0")
    section4.pack(fill="x", padx=8, pady=(6,10))

    def save_png():
        out = preview["img"]
        if out.mode == "RGBA":
            out = out.convert("RGB")
        out.save("result.png")
        messagebox.showinfo("Збережено", "Файл result.png збережено у поточній теці.")

    def save_as():
        out = preview["img"]
        fname = filedialog.asksaveasfilename(
            title="Зберегти як...",
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg;*.jpeg"), ("BMP", "*.bmp"), ("WEBP", "*.webp")]
        )
        if not fname: return
        img_to_save = out
        if Path(fname).suffix.lower() in (".jpg", ".jpeg") and img_to_save.mode == "RGBA":
            img_to_save = img_to_save.convert("RGB")
        img_to_save.save(fname)
        messagebox.showinfo("Збережено", f"Файл збережено: {fname}")

    def reset_all():
        """М'який скидання: повернутися до 'original' у пам'яті, повзунки = 1.0."""
        nonlocal current_base
        current_base = original.copy()
        sliders_reset()

    def factory_reset():
        """Повний 'заводський' скидання: перечитати файл з диска, обнулити все."""
        nonlocal original, current_base
        original = load_factory_image()
        current_base = original.copy()
        sliders_reset()
        messagebox.showinfo("Скидання", "Повернуто до заводських налаштувань (файл перечитано з диска).")

    tk.Button(section4, text="Зберегти (result.png)", command=save_png).pack(fill="x", padx=8, pady=4)
    tk.Button(section4, text="Зберегти як...", command=save_as).pack(fill="x", padx=8, pady=4)
    tk.Button(section4, text="Скинути всі зміни", command=reset_all).pack(fill="x", padx=8, pady=4)
    tk.Button(section4, text="Заводські налаштування", command=factory_reset).pack(fill="x", padx=8, pady=4)

    # Початковий рендер
    repaint()

# ============== Головне вікно ==============
root = tk.Tk()
root.title("Лабораторна №2 (Галерея + Редактор)")
root.geometry("520x210")

info = (
    "Лабораторна №2\n"
    "1) Галерея (pack, Назад/Вперед, циклічність)\n"
    "2) Редактор (повзунки, фільтри, геометрія, збереження, «заводські»)"
)
tk.Label(root, text=info, justify="left").pack(pady=10, padx=10)

btns = tk.Frame(root); btns.pack(pady=6, fill="x", padx=10)
tk.Button(btns, text="Відкрити Галерею (Завдання 1)", command=open_gallery).pack(side="left", expand=True, fill="x", padx=5)
tk.Button(btns, text="Відкрити Редактор (Завдання 2)", command=open_editor).pack(side="right", expand=True, fill="x", padx=5)

root.mainloop()
