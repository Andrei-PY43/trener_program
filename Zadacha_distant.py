import os
import asyncio
import threading
from queue import Queue

ROOT = os.path.expanduser("~/Desktop/folder_main")
WORD = "world"
SENTINEL = None


def scan(folder: str, file_queue: Queue, all_files: list):
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isdir(path):
            scan(path, file_queue, all_files)
        elif path.endswith(".txt"):
            all_files.append(path)
            file_queue.put(path)


def worker(file_queue: Queue, result_queue: Queue, word: str,
           processed: dict, lock: threading.Lock):
    while True:
        path = file_queue.get()
        if path is SENTINEL:
            file_queue.task_done()
            break

        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            count = text.lower().count(word.lower())
        except Exception:
            count = 0

        if count > 0:
            result_queue.put((path, count))

        with lock:
            processed["count"] += 1

        file_queue.task_done()


async def progress_printer(processed: dict, total: int, lock: threading.Lock):
    while True:
        with lock:
            done = processed["count"]

        print(f"Обработано {done} / {total}")
        if done >= total:
            break

        await asyncio.sleep(0.3)


def main():
    if not os.path.isdir(ROOT):
        print("Папка не найдена:", ROOT)
        print("Проверь, что folder_main действительно на Рабочем столе.")
        return

    file_queue = Queue()
    result_queue = Queue()

    all_files = []
    scan(ROOT, file_queue, all_files)
    total = len(all_files)

    if total == 0:
        print("В папке нет .txt файлов:", ROOT)
        return

    processed = {"count": 0}
    lock = threading.Lock()

    threads = []
    for _ in range(2):
        t = threading.Thread(
            target=worker,
            args=(file_queue, result_queue, WORD, processed, lock),
            daemon=True
        )
        t.start()
        threads.append(t)

    for _ in range(2):
        file_queue.put(SENTINEL)

    asyncio.run(progress_printer(processed, total, lock))

    file_queue.join()

    results = []
    while not result_queue.empty():
        results.append(result_queue.get())

    results.sort(key=lambda x: x[1], reverse=True)

    print("\n=== Найдено слово:", WORD, "===")
    total_found = 0
    for path, cnt in results:
        print(f"{cnt}  |  {path}")
        total_found += cnt

    print(f"\nВсего вхождений '{WORD}': {total_found}")


if __name__ == "__main__":
    main()