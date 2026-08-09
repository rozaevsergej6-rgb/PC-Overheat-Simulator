import pygame
import sys
import math
import json
import os

pygame.init()

# ============================================================
# НАСТРОЙКИ
# ============================================================

WIDTH = 1100
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PC Overheat Simulator 2.0")

clock = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 22)
SMALL = pygame.font.SysFont("arial", 17)
BIG = pygame.font.SysFont("arial", 34, bold=True)
TITLE = pygame.font.SysFont("arial", 42, bold=True)

SAVE_FILE = "pc_save.json"

# ============================================================
# КОМПЛЕКТУЮЩИЕ
# ============================================================

CPUS = [
    {
        "name": "Ryzen 3 3200G",
        "price": 0,
        "power": 65,
        "heat": 1.0,
        "performance": 100
    },
    {
        "name": "Ryzen 5 3600",
        "price": 500,
        "power": 95,
        "heat": 1.25,
        "performance": 145
    },
    {
        "name": "Ryzen 7 5800X",
        "price": 1500,
        "power": 105,
        "heat": 1.5,
        "performance": 200
    },
    {
        "name": "Core i9 14900K",
        "price": 5000,
        "power": 253,
        "heat": 2.3,
        "performance": 330
    }
]

GPUS = [
    {
        "name": "GT 1030",
        "price": 0,
        "power": 30,
        "heat": 0.4,
        "performance": 40
    },
    {
        "name": "GTX 1650",
        "price": 700,
        "power": 75,
        "heat": 0.8,
        "performance": 100
    },
    {
        "name": "RTX 3060",
        "price": 2000,
        "power": 170,
        "heat": 1.4,
        "performance": 220
    },
    {
        "name": "RTX 4090",
        "price": 9000,
        "power": 450,
        "heat": 3.0,
        "performance": 500
    }
]

COOLERS = [
    {
        "name": "Стоковый кулер",
        "price": 0,
        "cooling": 1.0
    },
    {
        "name": "Башня 120 мм",
        "price": 400,
        "cooling": 1.7
    },
    {
        "name": "Башня 140 мм",
        "price": 900,
        "cooling": 2.5
    },
    {
        "name": "Водянка 360 мм",
        "price": 2500,
        "cooling": 4.0
    }
]

CASES = [
    {
        "name": "Обычный корпус",
        "price": 0,
        "airflow": 1.0
    },
    {
        "name": "Gaming корпус",
        "price": 600,
        "airflow": 1.3
    },
    {
        "name": "Mesh корпус",
        "price": 1200,
        "airflow": 1.7
    },
    {
        "name": "Open Frame",
        "price": 2500,
        "airflow": 2.2
    }
]

# ============================================================
# ИГРОК
# ============================================================

money = 1000

cpu = 0
gpu = 0
cooler = 0
case = 0

temperature = 35.0

load_cpu = False
load_gpu = False

shutdown = False

test_time = 0
total_score = 0

message = "ПК готов к работе"

fps = 0

# ============================================================
# СОХРАНЕНИЕ
# ============================================================

def save_game():

    data = {
        "money": money,
        "cpu": cpu,
        "gpu": gpu,
        "cooler": cooler,
        "case": case
    }

    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)

    except:
        pass


def load_game():

    global money
    global cpu
    global gpu
    global cooler
    global case

    if not os.path.exists(SAVE_FILE):
        return

    try:

        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        money = data.get("money", 1000)
        cpu = data.get("cpu", 0)
        gpu = data.get("gpu", 0)
        cooler = data.get("cooler", 0)
        case = data.get("case", 0)

    except:
        pass


load_game()

# ============================================================
# ЦВЕТ ТЕМПЕРАТУРЫ
# ============================================================

def temp_color(t):

    if t < 60:
        return (70, 220, 100)

    if t < 75:
        return (220, 220, 70)

    if t < 90:
        return (255, 160, 40)

    if t < 100:
        return (255, 70, 50)

    return (180, 0, 0)

# ============================================================
# КНОПКА
# ============================================================

def draw_button(rect, text, enabled=True):

    x, y, w, h = rect

    if enabled:
        color = (55, 100, 170)
    else:
        color = (60, 60, 65)

    pygame.draw.rect(
        screen,
        color,
        rect,
        border_radius=8
    )

    label = SMALL.render(
        text,
        True,
        (255, 255, 255)
    )

    screen.blit(
        label,
        (
            x + (w - label.get_width()) // 2,
            y + (h - label.get_height()) // 2
        )
    )

# ============================================================
# ПЕРЕЗАПУСК ТЕСТА
# ============================================================

def reset_test():

    global temperature
    global shutdown
    global load_cpu
    global load_gpu
    global test_time
    global total_score
    global message

    temperature = 35

    shutdown = False

    load_cpu = False
    load_gpu = False

    test_time = 0
    total_score = 0

    message = "Новый тест запущен"

# ============================================================
# ПОКУПКА
# ============================================================

def buy_component(category, index):

    global money
    global cpu
    global gpu
    global cooler
    global case
    global message

    if category == "cpu":

        item = CPUS[index]

        if index <= cpu:
            message = "Этот процессор уже установлен"
            return

        price = item["price"] - CPUS[cpu]["price"]

        if money >= price:

            money -= price
            cpu = index

            message = f"Установлен {item['name']}"

        else:

            message = "Недостаточно денег!"

    elif category == "gpu":

        item = GPUS[index]

        if index <= gpu:
            message = "Эта видеокарта уже установлена"
            return

        price = item["price"] - GPUS[gpu]["price"]

        if money >= price:

            money -= price
            gpu = index

            message = f"Установлена {item['name']}"

        else:

            message = "Недостаточно денег!"

    elif category == "cooler":

        item = COOLERS[index]

        if index <= cooler:
            message = "Этот кулер уже установлен"
            return

        price = item["price"] - COOLERS[cooler]["price"]

        if money >= price:

            money -= price
            cooler = index

            message = f"Установлен {item['name']}"

        else:

            message = "Недостаточно денег!"

    elif category == "case":

        item = CASES[index]

        if index <= case:
            message = "Этот корпус уже установлен"
            return

        price = item["price"] - CASES[case]["price"]

        if money >= price:

            money -= price
            case = index

            message = f"Установлен корпус: {item['name']}"

        else:

            message = "Недостаточно денег!"

    save_game()

# ============================================================
# РАСЧЁТ ХАРАКТЕРИСТИК
# ============================================================

def get_power():

    return CPUS[cpu]["power"] + GPUS[gpu]["power"]


def get_performance():

    return CPUS[cpu]["performance"] + GPUS[gpu]["performance"]


def get_cooling():

    return COOLERS[cooler]["cooling"] * CASES[case]["airflow"]

# ============================================================
# ОСНОВНОЙ ЦИКЛ
# ============================================================

running = True

while running:

    dt = clock.tick(60) / 1000

    # ========================================================
    # СОБЫТИЯ
    # ========================================================

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            save_game()

            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            mx, my = pygame.mouse.get_pos()

            # CPU
            if 30 <= mx <= 280 and 470 <= my <= 510:

                buy_component("cpu", 1)

            if 30 <= mx <= 280 and 515 <= my <= 555:

                buy_component("cpu", 2)

            if 30 <= mx <= 280 and 560 <= my <= 600:

                buy_component("cpu", 3)

            # GPU
            if 300 <= mx <= 550 and 470 <= my <= 510:

                buy_component("gpu", 1)

            if 300 <= mx <= 550 and 515 <= my <= 555:

                buy_component("gpu", 2)

            if 300 <= mx <= 550 and 560 <= my <= 600:

                buy_component("gpu", 3)

            # COOLER
            if 570 <= mx <= 820 and 470 <= my <= 510:

                buy_component("cooler", 1)

            if 570 <= mx <= 820 and 515 <= my <= 555:

                buy_component("cooler", 2)

            if 570 <= mx <= 820 and 560 <= my <= 600:

                buy_component("cooler", 3)

            # CASE
            if 840 <= mx <= 1070 and 470 <= my <= 510:

                buy_component("case", 1)

            if 840 <= mx <= 1070 and 515 <= my <= 555:

                buy_component("case", 2)

            if 840 <= mx <= 1070 and 560 <= my <= 600:

                buy_component("case", 3)

            # CPU LOAD
            if 50 <= mx <= 260 and 630 <= my <= 675:

                if not shutdown:

                    load_cpu = not load_cpu

            # GPU LOAD
            if 280 <= mx <= 490 and 630 <= my <= 675:

                if not shutdown:

                    load_gpu = not load_gpu

            # RESET
            if 510 <= mx <= 720 and 630 <= my <= 675:

                reset_test()

    # ========================================================
    # НАГРУЗКА
    # ========================================================

    power = get_power()

    cooling_power = get_cooling()

    if not shutdown:

        if load_cpu or load_gpu:

            heat = 0

            if load_cpu:
                heat += CPUS[cpu]["heat"]

            if load_gpu:
                heat += GPUS[gpu]["heat"]

            # Нагрев зависит от мощности
            heat += power / 200

            # Охлаждение
            cooling_effect = cooling_power * 0.8

            temperature += (
                heat - cooling_effect
            ) * dt

            test_time += dt

            # Очки
            if int(test_time) > total_score:

                total_score = int(test_time)

        else:

            # Остывание
            temperature -= cooling_power * 1.5 * dt

            if temperature < 30:
                temperature = 30

    # ========================================================
    # ТРОТТЛИНГ
    # ========================================================

    if temperature >= 90 and temperature < 105:

        message = "⚠ ТРОТТЛИНГ! Слишком высокая температура!"

    # ========================================================
    # ПЕРЕГРЕВ
    # ========================================================

    if temperature >= 105 and not shutdown:

        temperature = 105

        shutdown = True

        load_cpu = False
        load_gpu = False

        reward = int(total_score * 2 + get_performance())

        money += reward

        message = f"🔥 ПК перегрелся! Награда: ${reward}"

        save_game()

    # ========================================================
    # FPS
    # ========================================================

    fps = get_performance()

    # Если перегрев — производительность падает
    if temperature >= 90:
        fps *= 0.5

    if temperature >= 100:
        fps *= 0.2

    # ========================================================
    # РИСОВАНИЕ
    # ========================================================

    screen.fill((18, 20, 26))

    # Заголовок

    title = TITLE.render(
        "PC OVERHEAT SIMULATOR 2.0",
        True,
        (235, 235, 245)
    )

    screen.blit(
        title,
        (WIDTH // 2 - title.get_width() // 2, 15)
    )

    # ========================================================
    # ПК
    # ========================================================

    pygame.draw.rect(
        screen,
        (35, 38, 45),
        (40, 90, 440, 330),
        border_radius=15
    )

    pygame.draw.rect(
        screen,
        (12, 14, 18),
        (65, 115, 390, 280),
        border_radius=10
    )

    # CPU

    pygame.draw.rect(
        screen,
        temp_color(temperature),
        (145, 175, 130, 90)
    )

    cpu_label = SMALL.render(
        CPUS[cpu]["name"],
        True,
        (255, 255, 255)
    )

    screen.blit(
        cpu_label,
        (
            210 - cpu_label.get_width() // 2,
            210
        )
    )

    # Видеокарта

    pygame.draw.rect(
        screen,
        (55, 65, 75),
        (100, 300, 300, 45),
        border_radius=5
    )

    gpu_label = SMALL.render(
        GPUS[gpu]["name"],
        True,
        (220, 230, 240)
    )

    screen.blit(
        gpu_label,
        (
            250 - gpu_label.get_width() // 2,
            313
        )
    )

    # Вентилятор

    fan_x = 380
    fan_y = 200

    pygame.draw.circle(
        screen,
        (80, 85, 95),
        (fan_x, fan_y),
        45
    )

    pygame.draw.circle(
        screen,
        (25, 25, 30),
        (fan_x, fan_y),
        10
    )

    for angle in range(0, 360, 60):

        rad = math.radians(angle)

        x = fan_x + int(math.cos(rad) * 35)
        y = fan_y + int(math.sin(rad) * 35)

        pygame.draw.line(
            screen,
            (150, 160, 170),
            (fan_x, fan_y),
            (x, y),
            8
        )

    # ========================================================
    # ТЕМПЕРАТУРА
    # ========================================================

    temp = BIG.render(
        f"{temperature:.1f} °C",
        True,
        temp_color(temperature)
    )

    screen.blit(
        temp,
        (530, 100)
    )

    # Полоса

    pygame.draw.rect(
        screen,
        (55, 55, 60),
        (530, 155, 500, 35),
        border_radius=8
    )

    fill = min(temperature / 105, 1)

    pygame.draw.rect(
        screen,
        temp_color(temperature),
        (
            530,
            155,
            int(500 * fill),
            35
        ),
        border_radius=8
    )

    # ========================================================
    # ХАРАКТЕРИСТИКИ
    # ========================================================

    info = [
        f"💰 Деньги: ${money}",
        f"⚡ Потребление: {power} W",
        f"❄ Охлаждение: x{cooling_power:.1f}",
        f"🎮 Производительность: {int(fps)}",
        f"⏱ Тест: {test_time:.1f} сек"
    ]

    y = 220

    for text in info:

        label = FONT.render(
            text,
            True,
            (215, 215, 225)
        )

        screen.blit(
            label,
            (530, y)
        )

        y += 35

    # ========================================================
    # СОСТОЯНИЕ
    # ========================================================

    if shutdown:

        status = "💥 ПК ВЫКЛЮЧЕН"

    elif load_cpu or load_gpu:

        status = "🔥 НАГРУЗКА"

    else:

        status = "🟢 ПРОСТОЙ"

    status_label = BIG.render(
        status,
        True,
        temp_color(temperature)
    )

    screen.blit(
        status_label,
        (530, 390)
    )

    # ========================================================
    # МАГАЗИН
    # ========================================================

    shop_title = FONT.render(
        "МАГАЗИН",
        True,
        (255, 255, 255)
    )

    screen.blit(
        shop_title,
        (30, 435)
    )

    # CPU

    cpu_items = [
        CPUS[1]["name"],
        CPUS[2]["name"],
        CPUS[3]["name"]
    ]

    for i, name in enumerate(cpu_items):

        index = i + 1

        draw_button(
            (
                30,
                470 + i * 45,
                250,
                40
            ),
            f"{name} ${CPUS[index]['price']}",
            True
        )

    # GPU

    for i in range(3):

        index = i + 1

        draw_button(
            (
                300,
                470 + i * 45,
                250,
                40
            ),
            f"{GPUS[index]['name']} ${GPUS[index]['price']}",
            True
        )

    # COOLER

    for i in range(3):

        index = i + 1

        draw_button(
            (
                570,
                470 + i * 45,
                250,
                40
            ),
            f"{COOLERS[index]['name']} ${COOLERS[index]['price']}",
            True
        )

    # CASE

    for i in range(3):

        index = i + 1

        draw_button(
            (
                840,
                470 + i * 45,
                230,
                40
            ),
            f"{CASES[index]['name']} ${CASES[index]['price']}",
            True
        )

    # ========================================================
    # УПРАВЛЕНИЕ
    # ========================================================

    draw_button(
        (50, 630, 210, 45),
        "CPU LOAD"
    )

    draw_button(
        (280, 630, 210, 45),
        "GPU LOAD"
    )

    draw_button(
        (510, 630, 210, 45),
        "НОВЫЙ ТЕСТ"
    )

    # ========================================================
    # СООБЩЕНИЕ
    # ========================================================

    msg = SMALL.render(
        message,
        True,
        (220, 220, 230)
    )

    screen.blit(
        msg,
        (
            WIDTH // 2 - msg.get_width() // 2,
            680 - msg.get_height()
        )
    )

    pygame.display.flip()

pygame.quit()
sys.exit()