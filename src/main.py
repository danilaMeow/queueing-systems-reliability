
from pathlib import Path

from loader import load_parameters
from calculations import (
    calculate_mm1,
    calculate_mmn,
    calculate_reliability,
    calculate_deadline
)


def main():
    # Путь к файлу с исходными данными
    filename = Path(__file__).resolve().parent.parent / "data" / "parameters.csv"

    # Загрузка параметров из CSV
    queue, reliability = load_parameters(filename)

    # Расчет характеристик одноканальной системы
    mm1 = calculate_mm1(queue)

    # Расчет характеристик многоканальной системы
    mmn = calculate_mmn(queue)

    # Расчет надежности системы
    rel = calculate_reliability(reliability)

    # Расчет вероятности нарушения дедлайна
    deadline_results = calculate_deadline(queue, mm1, mmn)


    print("Системы массового обслуживания и надежность")
    print("-" * 65)

    # Вывод исходных параметров
    print()
    print("Исходные параметры")
    print("-" * 65)

    print(f"Интенсивность поступления заявок (λ): {queue.lam:.2f} заявок/с")
    print(f"Интенсивность обслуживания (μ): {queue.mu:.2f} заявок/с")
    print(f"Количество каналов (n): {queue.n}")
    print(f"Допустимое время ожидания (D): {queue.deadline:.3f} с")
    print(f"Среднее время между отказами (MTBF): {reliability.mtbf:.2f} ч")
    print(f"Среднее время восстановления (MTTR): {reliability.mttr:.2f} ч")

    # Вывод характеристик M/M/1
    print()
    print("Одноканальная система M/M/1")
    print("-" * 65)

    print(f"Коэффициент загрузки (ρ): {mm1['rho']:.3f}")
    print(f"Вероятность простоя (P₀): {mm1['p0']:.3f}")
    print(f"Среднее число заявок в системе (L): {mm1['l']:.3f}")
    print(f"Среднее число заявок в очереди (Lq): {mm1['lq']:.3f}")
    print(f"Среднее время пребывания в системе (W): {mm1['w']:.3f} с")
    print(f"Среднее время ожидания в очереди (Wq): {mm1['wq']:.3f} с")

    # Вывод характеристик M/M/n
    print()
    print(f"Многоканальная система M/M/{queue.n}")
    print("-" * 65)

    print(f"Количество каналов (n): {queue.n}")
    print(f"Коэффициент загрузки одного канала (ρ): {mmn['rho']:.3f}")
    print(f"Вероятность отсутствия заявок (P₀): {mmn['p0']:.3f}")
    print(f"Вероятность ожидания (Pож): {mmn['pwait']:.3f}")
    print(f"Среднее число заявок в системе (L): {mmn['l']:.3f}")
    print(f"Среднее число заявок в очереди (Lq): {mmn['lq']:.3f}")
    print(f"Среднее время пребывания в системе (W): {mmn['w']:.3f} с")
    print(f"Среднее время ожидания в очереди (Wq): {mmn['wq']:.3f} с")

    # Вывод показателей надежности
    print()
    print("Надежность системы")
    print("-" * 65)

    print(f"Коэффициент готовности (Kг): {rel['kg']:.5f}")
    print(f"Коэффициент простоя из-за отказов (Kп): {rel['kp']:.5f}")
    print(f"Готовность системы: {rel['availability_percent']:.2f} %")
    print(f"Простой из-за отказов: {rel['downtime_percent']:.2f} %")

    # Вывод вероятностей нарушения дедлайна
    print()
    print("Проверка дедлайна")
    print("-" * 65)

    print(f"Допустимое время ожидания (D): {queue.deadline:.3f} с")
    print()
    print("Система M/M/1:")
    print(f"Вероятность нарушения: {deadline_results['p_mm1'] * 100:.4f} %")
    print(f"Вероятность соблюдения: {deadline_results['ok_mm1'] * 100:.4f} %")

    print()
    print(f"Система M/M/{queue.n}:")
    print(f"Вероятность нарушения: {deadline_results['p_mmn'] * 100:.4f} %")
    print(f"Вероятность соблюдения: {deadline_results['ok_mmn'] * 100:.4f} %")

    # Сравнение одноканальной и многоканальной систем
    print()
    print("Сравнение систем")
    print("-" * 65)

    print(f"{'Показатель':<35}{'M/M/1':>12}{'M/M/n':>12}")
    print("-" * 65)
    print(f"{'Загрузка одного канала':<35}{mm1['rho']:>12.3f}{mmn['rho']:>12.3f}")
    print(f"{'Число заявок в очереди':<35}{mm1['lq']:>12.3f}{mmn['lq']:>12.3f}")
    print(f"{'Время ожидания, с':<35}{mm1['wq']:>12.3f}{mmn['wq']:>12.3f}")
    print(f"{'Время в системе, с':<35}{mm1['w']:>12.3f}{mmn['w']:>12.3f}")

    # Итоговый вывод
    print()
    print("Вывод")
    print("-" * 65)

    if mmn["wq"] < mm1["wq"]:
        print(f"Система M/M/{queue.n} обеспечивает меньшее время ожидания заявок")
    elif mmn["wq"] == mm1["wq"]:
        print("Среднее время ожидания в системах одинаковое")
    else:
        print("Одноканальная система обеспечивает меньшее время ожидания")

    if deadline_results["p_mmn"] < deadline_results["p_mm1"]:
        print(f"Вероятность нарушения дедлайна в M/M/{queue.n} ниже, чем в M/M/1")
    elif deadline_results["p_mmn"] == deadline_results["p_mm1"]:
        print("Вероятность нарушения дедлайна в системах одинаковая")
    else:
        print("Вероятность нарушения дедлайна в M/M/1 ниже")

    print(f"Коэффициент готовности оборудования составляет {rel['availability_percent']:.2f} %")
    print("Расчеты выполнены для устойчивых систем без учета влияния отказов на очередь")


if __name__ == "__main__":
    main()
