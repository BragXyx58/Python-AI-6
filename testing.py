import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import pyodbc
import math

CONN_STR = (
    r'DRIVER={SQL Server};'
    r'SERVER=DESKTOP-72PPb63\SQLEXPRESS;'
    r'DATABASE=QABotDB;'
    r'Trusted_Connection=yes;'
)


def analyze_image(filepath):
    try:
        img = Image.open(filepath).convert('L').point(lambda x: 0 if x < 128 else 255, '1')
        img_inverted = Image.eval(img, lambda x: 255 - x)
        bbox = img_inverted.getbbox()
        if not bbox: return None

        x1, y1, x2, y2 = bbox
        w, h = x2 - x1, y2 - y1
        crop = img_inverted.crop(bbox)

        pixels = 0
        for p in crop.getdata():
            if p > 0: pixels += 1

        aspect_ratio = max(w, h) / (min(w, h) if min(w, h) > 0 else 1)
        density = pixels / (w * h)

        return aspect_ratio, density
    except:
        return None


def find_nearest_neighbor(input_ar, input_dens):
    conn = pyodbc.connect(CONN_STR)
    cursor = conn.cursor()
    cursor.execute("SELECT Label, AspectRatio, Density FROM KnowledgeBase")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return "База пуста", 0

    best_label = "Неизвестно"
    min_distance = float('inf')

    print(f"\n--- Анализ нового объекта (AR={input_ar:.2f}, Dens={input_dens:.2f}) ---")

    for row in rows:
        db_label, db_ar, db_dens = row

        diff_ar = input_ar - db_ar
        diff_dens = (
                                input_dens - db_dens) * 10

        distance = math.sqrt(diff_ar ** 2 + diff_dens ** 2)

        if distance < min_distance:
            min_distance = distance
            best_label = db_label

    return best_label, min_distance


def check_file():
    file_path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg;*.png;*.jpeg")])
    if not file_path: return

    features = analyze_image(file_path)
    if not features:
        messagebox.showerror("Ошибка", "Не удалось найти объект на картинке")
        return

    ar, dens = features

    label, dist = find_nearest_neighbor(ar, dens)
    result_text = f"ИИ считает, что это: {label}\n(Уверенность: дистанция {dist:.2f})"
    if dist > 5.0:
        result_text += "\n\n(Очень большая дистанция. Возможно, ИИ сомневается)"

    messagebox.showinfo("Результат", result_text)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Проверка")
    root.geometry("300x150")

    btn = tk.Button(root, text="Загрузить фото", command=check_file, bg="#dddddd", height=3, width=20)
    btn.pack(expand=True)

    root.mainloop()