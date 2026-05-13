import asyncio
import csv
from pathlib import Path

from read_csv import read_csv
from connect_to_llm import llm
from model import Ans

struct_llm = llm.with_structured_output(Ans)

output_file = Path("result.csv")

count = 0
count_lock = asyncio.Lock()
write_lock = asyncio.Lock()


async def process_row(index: int, row: str, semaphore: asyncio.Semaphore):
    global count

    prompt = f"""
    Найди повторяющиеся двухзначные числа.

    ВАЖНО:
    - Совпадение существует только если числа полностью одинаковые.
    - 11 и 21 НЕ являются совпадением.
    - 18 и 18 являются совпадением.

    Верни:
    - Ans=true если найдено одинаковое число минимум 2 раза
    - first и second должны содержать одинаковое число
    - если совпадений нет:
      Ans=false
      first="нет данных"
      second="нет данных"

    Строка:
    {row}
    """

    async with semaphore:
        res = await struct_llm.ainvoke(prompt)

    data = res.model_dump()

    if data["Ans"]:
        async with count_lock:
            count += 1

    # Запись в CSV
    async with write_lock:
        with open(output_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            writer.writerow([
                index,
                row,
                data["Ans"]
            ])

    print(f"Готово: {index}")


async def main():
    semaphore = asyncio.Semaphore(10)
    tasks = []

    # Создаем CSV и записываем заголовки
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow([
            "index",
            "input_data",
            "has_duplicates"
        ])

    for index, row in enumerate(read_csv(), start=1):
        task = process_row(index, row, semaphore)
        tasks.append(task)

    await asyncio.gather(*tasks)

    print(f"Найдено {count} строк с одинаковыми двухзначными значениями")


if __name__ == "__main__":
    asyncio.run(main())