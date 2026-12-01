
import csv
import math
from pathlib import Path

from model import QueueSystem, Reliability


def load_parameters(filename):
    # Проверка существования файла
    if not Path(filename).is_file():
        raise ValueError("Файл с исходными данными не найден")

    # Загрузка параметров из CSV
    with open(filename, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        # Проверка заголовков CSV
        if reader.fieldnames is None:
            raise ValueError("CSV-файл пуст")

        # Обязательные столбцы
        required = {
            "lam",
            "mu",
            "n",
            "deadline",
            "mtbf",
            "mttr"
        }

        # Проверка отсутствующих столбцов
        missing = required - set(reader.fieldnames)

        if missing:
            raise ValueError(
                "Отсутствуют столбцы: " + ", ".join(sorted(missing))
            )

        # Получение первой строки данных
        row = next(reader, None)

        if row is None:
            raise ValueError("CSV-файл не содержит параметров")

        # Проверка количества строк
        if next(reader, None) is not None:
            raise ValueError("CSV-файл должен содержать только одну строку параметров")

        # Преобразование данных в числа
        try:
            lam = float(row["lam"])
            mu = float(row["mu"])
            n = int(row["n"])
            deadline = float(row["deadline"])
            mtbf = float(row["mtbf"])
            mttr = float(row["mttr"])

        except (ValueError, TypeError, OverflowError):
            raise ValueError("CSV-файл содержит некорректные числовые значения")

        numbers = [lam, mu, deadline, mtbf, mttr]

        if not all(math.isfinite(value) for value in numbers):
            raise ValueError("Числовые параметры должны быть конечными")

        # Проверка интенсивности поступления
        if lam < 0:
            raise ValueError("Интенсивность поступления (λ) не может быть отрицательной")

        # Проверка интенсивности обслуживания
        if mu <= 0:
            raise ValueError("Интенсивность обслуживания (μ) должна быть больше нуля")

        # Проверка количества каналов
        if n < 1:
            raise ValueError("Количество каналов (n) должно быть не меньше одного")

        # Проверка дедлайна
        if deadline < 0:
            raise ValueError("Допустимое время ожидания (D) не может быть отрицательным")

        # Проверка времени между отказами
        if mtbf <= 0:
            raise ValueError("Среднее время между отказами (MTBF) должно быть больше нуля")

        # Проверка времени восстановления
        if mttr < 0:
            raise ValueError("Среднее время восстановления (MTTR) не может быть отрицательным")

        # Проверка устойчивости M/M/1
        if lam >= mu:
            raise ValueError("Система M/M/1 неустойчива: λ должна быть меньше μ")

        # Проверка устойчивости M/M/n
        if lam >= n * mu:
            raise ValueError("Система M/M/n неустойчива: λ должна быть меньше n * μ")

        # Создание модели СМО
        queue = QueueSystem(
            lam=lam,
            mu=mu,
            n=n,
            deadline=deadline
        )

        # Создание модели надежности
        reliability = Reliability(
            mtbf=mtbf,
            mttr=mttr
        )

    return queue, reliability


if __name__ == "__main__":
    # Путь к файлу с исходными данными
    filename = Path(__file__).resolve().parent.parent / "data" / "parameters.csv"

    try:
        # Загрузка параметров
        queue, reliability = load_parameters(filename)

        # Вывод параметров СМО
        print("Параметры системы массового обслуживания:")
        print()
        print(f"Интенсивность поступления заявок (λ): {queue.lam:.2f} заявок/с")
        print(f"Интенсивность обслуживания (μ): {queue.mu:.2f} заявок/с")
        print(f"Количество каналов (n): {queue.n}")
        print(f"Допустимое время ожидания (D): {queue.deadline:.2f} с")

        print()

        # Вывод параметров надежности
        print("Параметры надежности:")
        print()
        print(f"Среднее время между отказами (MTBF): {reliability.mtbf:.2f} ч")
        print(f"Среднее время восстановления (MTTR): {reliability.mttr:.2f} ч")

    except (ValueError, OSError) as error:
        print(f"Ошибка загрузки данных: {error}")
