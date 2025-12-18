import os
import pyodbc

CONN_STR = (
    r'DRIVER={SQL Server};'
    r'SERVER=DESKTOP-72PPb63\SQLEXPRESS;'
    r'DATABASE=QABotDB;'
    r'Trusted_Connection=yes;'
)

folder_path = r'C:\Users\abrag\OneDrive\Документы\GitHub\Python-AI-6\images'


def stage_1_load_images(path_to_images):
    print(f"Подключаюсь к папке: {path_to_images}")

    if not os.path.exists(path_to_images):
        print("Ошибка: Папка не найдена!")
        return

    try:
        conn = pyodbc.connect(CONN_STR)
        cursor = conn.cursor()

        files = [f for f in os.listdir(path_to_images) if f.endswith(('.png', '.jpg', '.jpeg'))]
        print(f"Найдено файлов в папке: {len(files)}")

        count = 0
        for file in files:
            full_path = os.path.join(path_to_images, file)

            cursor.execute("SELECT COUNT(*) FROM SourceImages WHERE FilePath = ?", full_path)
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO SourceImages (FilePath) VALUES (?)", full_path)
                count += 1

        conn.commit()
        conn.close()
        print(f"Загружено новых изображений в БД: {count}")

    except Exception as e:
        print(f"Произошла ошибка: {e}")


stage_1_load_images(folder_path)