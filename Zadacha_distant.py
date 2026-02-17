import os
from queue import Queue



def scan(path):
    txt_files = []
    for root, dirs, files in os.walk(path):
        for file in files:
            if file.endswith(".txt"):
                txt_files.append(os.path.join(root, file))
    return txt_files



path_to_folder = 'D:/Zadacha'
word = "привет"

files_list = scan(path_to_folder)


file_queue = Queue()
for f in files_list:
    file_queue.put(f)


total = file_queue.qsize()
processed = 0

print(f"Найдено файлов: {total}")

while not file_queue.empty():
    current_file = file_queue.get()
    processed += 1


    with open(current_file, 'r', encoding='utf-8') as f:
        if word in f.read():
            print(f"[НАЙДЕНО] {current_file}")


    print(f"Обработано: {processed}/{total}", end='\r')

print("\nГотово!")