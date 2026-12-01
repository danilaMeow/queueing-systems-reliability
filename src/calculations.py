
import math

from model import QueueSystem, Reliability


def calculate_mm1(queue: QueueSystem):
    # получаем интенсивности поступления и обслуживания
    lam = queue.lam
    mu = queue.mu

    # Проверка исходных параметров
    if lam < 0:
        raise ValueError("Интенсивность поступления не может быть отрицательной")

    if mu <= 0:
        raise ValueError("Интенсивность обслуживания должна быть больше нуля")

    # Коэффициент загрузки одного канала
    rho = lam / mu

    # Проверка устойчивости системы
    if rho >= 1:
        raise ValueError("Система M/M/1 неустойчива: λ >= μ")

    # Вероятность отсутствия заявок в системе
    p0 = 1 - rho

    # Среднее число заявок в системе
    l = rho / (1 - rho)

    # Среднее число заявок в очереди
    lq = rho ** 2 / (1 - rho)

    # Среднее время пребывания заявки в системе
    w = 1 / (mu - lam)

    # Среднее время ожидания заявки в очереди
    wq = rho / (mu - lam)

    return {
        "rho": rho,
        "p0": p0,
        "l": l,
        "lq": lq,
        "w": w,
        "wq": wq
    }


def calculate_mmn(queue: QueueSystem):
    # получаем исходные параметры системы
    lam = queue.lam
    mu = queue.mu
    n = queue.n

    # Проверка исходных параметров
    if lam < 0:
        raise ValueError("Интенсивность поступления не может быть отрицательной")

    if mu <= 0:
        raise ValueError("Интенсивность обслуживания должна быть больше нуля")

    if n < 1:
        raise ValueError("Количество каналов должно быть не меньше одного")

    # Общая предложенная нагрузка
    a = lam / mu

    # Средняя загрузка одного канала
    rho = lam / (n * mu)

    # Проверка устойчивости многоканальной системы
    if rho >= 1:
        raise ValueError("Система M/M/n неустойчива: λ >= n * μ")

    # Вычисление суммы для вероятности простоя
    total = 0.0

    for k in range(n):
        total += a ** k / math.factorial(k)

    # Учитывание состояний с занятыми каналами и очередью
    tail = a ** n / (math.factorial(n) * (1 - rho))

    # Вероятность отсутствия заявок в системе
    p0 = 1 / (total + tail)

    # Вероятность того, что заявке придется ожидать
    pwait = tail * p0

    # Среднее количество заявок в очереди
    lq = pwait * rho / (1 - rho)

    # Среднее количество заявок в системе
    l = lq + a

    # Среднее время ожидания в очереди
    if lam == 0:
        wq = 0.0
    else:
        wq = lq / lam

    # Среднее время пребывания в системе
    w = wq + 1 / mu

    return {
        "rho": rho,
        "p0": p0,
        "pwait": pwait,
        "l": l,
        "lq": lq,
        "w": w,
        "wq": wq
    }


def calculate_reliability(reliability: Reliability):
    # получаем исходные параметры надежности
    mtbf = reliability.mtbf
    mttr = reliability.mttr

    # Проверка исходных параметров
    if mtbf <= 0:
        raise ValueError("MTBF должен быть больше нуля")

    if mttr < 0:
        raise ValueError("MTTR не может быть отрицательным")

    # Коэффициент готовности системы
    kg = mtbf / (mtbf + mttr)

    # Коэффициент простоя системы
    kp = mttr / (mtbf + mttr)

    # Перевод коэффициентов в проценты
    availability_percent = kg * 100
    downtime_percent = kp * 100

    return {
        "kg": kg,
        "kp": kp,
        "availability_percent": availability_percent,
        "downtime_percent": downtime_percent
    }


def calculate_deadline(queue: QueueSystem, mm1, mmn):
    # получаем параметры системы
    lam = queue.lam
    mu = queue.mu
    n = queue.n
    deadline = queue.deadline

    # Проверка допустимого времени ожидания
    if deadline < 0:
        raise ValueError("Дедлайн не может быть отрицательным")

    # Вероятность нарушения дедлайна для M/M/1
    p_mm1 = mm1["rho"] * math.exp(
        -(mu - lam) * deadline
    )

    # Вероятность нарушения дедлайна для M/M/n
    p_mmn = mmn["pwait"] * math.exp(
        -(n * mu - lam) * deadline
    )

    # Вероятность соблюдения дедлайна
    ok_mm1 = 1 - p_mm1
    ok_mmn = 1 - p_mmn

    return {
        "p_mm1": p_mm1,
        "p_mmn": p_mmn,
        "ok_mm1": ok_mm1,
        "ok_mmn": ok_mmn
    }


if __name__ == "__main__":
    # Параметры для сравнения M/M/1 и M/M/n
    queue = QueueSystem(
        lam=3,
        mu=5,
        n=3,
        deadline=0.5
    )

    # Параметры надежности
    reliability = Reliability(
        mtbf=1000,
        mttr=5
    )

    # Расчет одноканальной системы
    mm1 = calculate_mm1(queue)

    print("Расчет характеристик СМО M/M/1")
    print()
    print(f"Коэффициент загрузки (ρ): {mm1['rho']:.3f}")
    print(f"Вероятность простоя (P₀): {mm1['p0']:.3f}")
    print(f"Среднее число заявок в системе (L): {mm1['l']:.3f}")
    print(f"Среднее число заявок в очереди (Lq): {mm1['lq']:.3f}")
    print(f"Среднее время пребывания в системе (W): {mm1['w']:.3f} с")
    print(f"Среднее время ожидания в очереди (Wq): {mm1['wq']:.3f} с")

    print()

    # Расчет многоканальной системы
    mmn = calculate_mmn(queue)

    print(f"Расчет характеристик СМО M/M/{queue.n}")
    print()
    print(f"Количество каналов (n): {queue.n}")
    print(f"Коэффициент загрузки одного канала (ρ): {mmn['rho']:.3f}")
    print(f"Вероятность простоя всей системы (P₀): {mmn['p0']:.3f}")
    print(f"Вероятность ожидания (Pож): {mmn['pwait']:.3f}")
    print(f"Среднее число заявок в системе (L): {mmn['l']:.3f}")
    print(f"Среднее число заявок в очереди (Lq): {mmn['lq']:.3f}")
    print(f"Среднее время пребывания в системе (W): {mmn['w']:.3f} с")
    print(f"Среднее время ожидания в очереди (Wq): {mmn['wq']:.3f} с")

    print()
    print("Сравнение систем")
    print()
    print(f"Время ожидания M/M/1: {mm1['wq']:.3f} с")
    print(f"Время ожидания M/M/{queue.n}: {mmn['wq']:.3f} с")
    print(f"Сокращение времени ожидания: {mm1['wq'] - mmn['wq']:.3f} с")

    print()

    # Расчет надежности системы
    rel = calculate_reliability(reliability)

    print("Расчет надежности системы")
    print()
    print(f"Среднее время между отказами (MTBF): {reliability.mtbf:.2f} ч")
    print(f"Среднее время восстановления (MTTR): {reliability.mttr:.2f} ч")
    print(f"Коэффициент готовности (Kг): {rel['kg']:.5f}")
    print(f"Коэффициент простоя (Kп): {rel['kp']:.5f}")
    print(f"Готовность системы: {rel['availability_percent']:.2f} %")
    print(f"Простой из-за отказов: {rel['downtime_percent']:.2f} %")

    print()

    # Расчет вероятности нарушения дедлайна
    deadline_results = calculate_deadline(queue, mm1, mmn)

    print("Расчет вероятности нарушения дедлайна")
    print()
    print(f"Допустимое время ожидания (D): {queue.deadline:.3f} с")

    print()
    print("Система M/M/1")
    print(f"Вероятность нарушения дедлайна: {deadline_results['p_mm1']:.6f}")
    print(f"Вероятность нарушения дедлайна: {deadline_results['p_mm1'] * 100:.4f} %")
    print(f"Вероятность соблюдения дедлайна: {deadline_results['ok_mm1'] * 100:.4f} %")

    print()
    print(f"Система M/M/{queue.n}")
    print(f"Вероятность нарушения дедлайна: {deadline_results['p_mmn']:.6f}")
    print(f"Вероятность нарушения дедлайна: {deadline_results['p_mmn'] * 100:.4f} %")
    print(f"Вероятность соблюдения дедлайна: {deadline_results['ok_mmn'] * 100:.4f} %")
