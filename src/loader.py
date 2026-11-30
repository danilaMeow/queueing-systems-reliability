
import csv
from pathlib import Path

from model import QueueSystem, Reliability


def load_parameters(filename):
    # Загрузка параметров СМО и надежности из CSV.

    with open(filename, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        # Получаем первую строку с параметрами.
        row = next(reader, None)

        if row is None:
            raise ValueError("Файл CSV не содержит данных")

        # Создаем модель системы массового обслуживания.
        queue = QueueSystem(
            lam=float(row["lam"]),
            mu=float(row["mu"]),
            n=int(row["n"]),
            deadline=float(row["deadline"])
        )

        # Создаем модель надежности.
        reliability = Reliability(
            mtbf=float(row["mtbf"]),
            mttr=float(row["mttr"])
        )

    return queue, reliability


if __name__ == "__main__":
    # Путь к файлу с входными данными.
    filename = Path(__file__).resolve().parent.parent / "data" / "parameters.csv"

    # Загружаем данные.
    queue, reliability = load_parameters(filename)

    # Выводим параметры СМО.
    print("Параметры системы массового обслуживания:")
    print()
    print(f"Интенсивность поступления заявок (λ): {queue.lam:.2f} заявок/с")
    print(f"Интенсивность обслуживания (μ): {queue.mu:.2f} заявок/с")
    print(f"Количество каналов (n): {queue.n}")
    print(f"Допустимое время ожидания (D): {queue.deadline:.2f} с")

    print()

    # Выводим параметры надежности.
    print("Параметры надежности:")
    print()
    print(f"Среднее время между отказами (MTBF): {reliability.mtbf:.2f} ч")
    print(f"Среднее время восстановления (MTTR): {reliability.mttr:.2f} ч")
