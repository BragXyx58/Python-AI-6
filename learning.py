import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import pyodbc
import os
import statistics

CONN_STR = (
    r'DRIVER={SQL Server};'
    r'SERVER=DESKTOP-72PPb63\SQLEXPRESS;'
    r'DATABASE=QABotDB;'
    r'Trusted_Connection=yes;'
)


class TrainerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Training")
        self.root.geometry("500x550")

        self.lbl_info = tk.Label(root, text="Loading...", font=("Arial", 10))
        self.lbl_info.pack(pady=5)

        self.canvas = tk.Canvas(root, width=300, height=300, bg="#f0f0f0", relief="sunken", borderwidth=1)
        self.canvas.pack(pady=10)

        self.lbl_stats = tk.Label(root, text="", font=("Courier", 10))
        self.lbl_stats.pack(pady=5)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=20)

        btn_yes = tk.Button(btn_frame, text="PENCIL", bg="#aaffaa", width=20, height=3,
                            command=lambda: self.save_decision("Pencil"))
        btn_yes.pack(side=tk.LEFT, padx=10)

        btn_no = tk.Button(btn_frame, text="NOT PENCIL", bg="#ffaaaa", width=20, height=3,
                           command=lambda: self.save_decision("NotPencil"))
        btn_no.pack(side=tk.LEFT, padx=10)

        self.conn = pyodbc.connect(CONN_STR)
        self.current_id = None
        self.current_features = None

        self.load_next_image()

    def get_features_and_bbox(self, img_binary, img_original):
        bbox = img_binary.getbbox()
        if not bbox:
            return None

        x1, y1, x2, y2 = bbox
        w = x2 - x1
        h = y2 - y1

        crop_bw = img_binary.crop(bbox)
        pixels = 0
        for p in crop_bw.getdata():
            if p > 0:
                pixels += 1

        long_side = max(w, h)
        short_side = min(w, h) if min(w, h) > 0 else 1
        aspect_ratio = long_side / short_side
        density = pixels / (w * h)

        avg_brightness = 0
        if img_original:
            crop_color = img_original.crop(bbox).convert('L')
            data = list(crop_color.getdata())
            if data:
                avg_brightness = statistics.mean(data)

        return (aspect_ratio, density, avg_brightness, bbox)

    def load_next_image(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT TOP 1 ID, FilePath FROM SourceImages WHERE Processed = 0")
        row = cursor.fetchone()

        if not row:
            self.lbl_info.config(text="Database empty or all processed!")
            self.canvas.delete("all")
            messagebox.showinfo("Done", "Training finished.")
            return

        self.current_id, file_path = row

        if not os.path.exists(file_path):
            self.mark_processed()
            self.load_next_image()
            return

        try:
            original_img = Image.open(file_path)

            bw_img = original_img.convert('L').point(lambda x: 0 if x < 128 else 255, '1')
            img_for_ai = Image.eval(bw_img, lambda x: 255 - x)

            res = self.get_features_and_bbox(img_for_ai, original_img)

            if not res:
                self.mark_processed()
                self.load_next_image()
                return

            ar, dens, bright, bbox = res
            self.current_features = (ar, dens, bright)

            display_crop = original_img.crop(bbox)
            display_crop.thumbnail((300, 300), Image.Resampling.LANCZOS)

            self.tk_img = ImageTk.PhotoImage(display_crop)
            self.canvas.create_image(150, 150, image=self.tk_img)

            self.lbl_info.config(text=f"File: {os.path.basename(file_path)}")
            self.lbl_stats.config(text=f"AR: {ar:.1f} | Dens: {dens:.2f} | Bright: {bright:.1f}")

        except Exception as e:
            print(f"Error: {e}")
            self.mark_processed()
            self.load_next_image()

    def mark_processed(self):
        cursor = self.conn.cursor()
        cursor.execute("UPDATE SourceImages SET Processed = 1 WHERE ID = ?", self.current_id)
        self.conn.commit()

    def save_decision(self, label):
        if not self.current_features: return

        ar, dens, bright = self.current_features

        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO KnowledgeBase (Label, AspectRatio, Density, AvgBrightness) VALUES (?, ?, ?, ?)",
            (label, ar, dens, bright)
        )
        self.conn.commit()

        self.mark_processed()
        self.load_next_image()


if __name__ == "__main__":
    root = tk.Tk()
    app = TrainerApp(root)
    root.mainloop()