# -*- coding: utf-8 -*-
# Анимация «monitor» для ExplodedAssembly — это ДАННЫЕ, не программа.
# Источник: написана Claude по модели van_v1_rect_pan (vanmodel/monitor_mount.py), 2026-11-26.
#
# Поворотная рама монитора 24″ на стойке у кухни (GalleyPost_Front). ▶ — открыть, ◀ — сложить.
# Рама с монитором поворачивается на +90° вокруг вертикальной оси петель (X 2973.49, Y 903.0667 — 4 мм перед лицевой
# гранью переднего косяка, над стыком косяк | стойка рамы): из положения «вдоль борта, экран в салон (−Y)» в положение
# «поперёк кухни, экран вперёд (+X)». Конец хода — нижняя перекладина прилипает к магниту MonitorMagnet_Open (⌀20×6) на упоре;
# магнит толщиной 6 мм сам служит упором, поэтому рама открывается на 88.27° (сводка модели считает угол по касанию).
# Перед поворотом открыть защёлку №1 (MonitorLatchFolded — она едет с рамой).
# Поворот в ExplodedAssembly — это Bolt Group: revolutions = 88.27/360 = +0.24518 оборота, distance = 0.
# Неподвижные половины петель (MonitorHinge_*) стоят на оси; подвижные (MonitorHingeLeaf_*) едут с рамой.
#
# name — внутреннее имя детали (obj.Name); vec — направление (для Bolt Group — ось); rot_axis / rot_center — ось и центр.
# Собрать файл анимации на свежей модели — макрос animation/ea_build.FCMacro.

SEQUENCE = 'monitor'

MODELS = ['van_v1_rect_pan']

STEPS = [
    {   # 1
        'label': 'Рама монитора — открыть до магнита (88°, экран вперёд)',
        'kind': 'bolt',
        'distance': 0.0,
        'steps': 90,
        'step_time': 0.01,
        'revolutions': 0.24518,
        'parts': [
            {'name': 'MonitorFrame_HingeStile', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Frame stile (hinge)
            {'name': 'MonitorFrame_VesaStile', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Frame stile (VESA)
            {'name': 'MonitorFrame_ArmTop', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Frame top rail
            {'name': 'MonitorFrame_ArmBottom', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Frame bottom rail
            {'name': 'MonitorFrame_Bracket_1', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Frame corner bracket #1
            {'name': 'MonitorFrame_Bracket_2', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Frame corner bracket #2
            {'name': 'MonitorFrame_Bracket_3', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Frame corner bracket #3
            {'name': 'MonitorFrame_Bracket_4', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Frame corner bracket #4
            {'name': 'MonitorHingeLeaf_1', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Hinge #1 moving leaf
            {'name': 'MonitorHingeLeaf_2', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Hinge #2 moving leaf
            {'name': 'MonitorVesaPlate', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # VESA 100 plate
            {'name': 'Monitor_24', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Monitor 24″
            {'name': 'MonitorLatchFolded', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Draw latch #1 (folded)
            {'name': 'MonitorMagnetStrike_Open', 'vec': (0.0, 0.0, 1.0), 'rot_axis': (0.0, 0.0, 1.0), 'rot_center': (2973.49, 903.0667, 0.0)},  # Magnet steel strike
        ],
    },
]

# Объекты, скрытые в файле анимации на момент экспорта; ea_build скроет их снова.
HIDDEN = [
]
