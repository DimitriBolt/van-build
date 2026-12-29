# Анимации → модель van_v1_rect_pan (последняя сборка)

Пишется при каждой сборке модели (`vanmodel/motion.py`): ходы и порядок шагов берутся из анимаций
(`animation/sequences/*.py` и файлы `*_anim_*.FCStd` рядом с моделью) и проверяются на модели.
⚠ — деталь упирается в другую деталь; ⓘ — выходит за кузов (приём «прилёт из-за кадра»).
Не препятствия: детали из ABSENT анимации и детали, унесённые целиком за кузов.

```
[Анимации → модель]  ходы и порядок — из анимаций; проверка: деталь проходит свой ход, не задевая то, что ещё стоит
  модель: van_v1_rect_pan
  assembly — animation/sequences/assembly.py: шагов 28, деталей 63
    не препятствия (ABSENT — в этом сценарии их ещё нет): BedWallLedger2x4, BedWallPanel, Electrical, Shower, Kitchen, Propane, WaterTankRect, ArchShelf, WallCabinets, Drawer_Upper, Drawer_Upper_Tailgate, Drawer_Upper_TailgateHinge, Drawer_Upper_Bag, Drawer_Upper_BagPicture, Drawer_Slide_driver, Drawer_Slide_passenger, Drawer_Leg_driver_1, Drawer_Leg_driver_2, Drawer_Lower, Drawer_Wheel_D1, Drawer_Wheel_D2, Drawer_Wheel_D3, Drawer_Wheel_P1, Drawer_Wheel_P2, Drawer_Wheel_P3
    порядок сборки (обратный разборке): Снять матрас → Снять настил → Снять поперечины кровати #1–#3 → Рейка у борта, болты, резина — сверху в проход → Рейка у борта — к стойкам кровати P1, Pf → Болты M8: рейка ↔ стойки кровати P1, Pf → Резина — между аркой и рейкой → B1 и клин — сверху в проход → B1 — на пол между D-стойкой и аркой → Клин B1 ↔ арка → Ножки ящика #1, #2 со скобами, стойки P3f и передняя с пластинами → Рейка прохода — на стойки P3f и переднюю, вплотную к ножкам ящика; винты M5 — сверху → Винты M5: рейка прохода ↔ ножки #1, #2 → Поперечины этажерки и L-пластины — сверху → L-пластины — под рейки и поперечины → Полка — сверху, под наклоном 41° → Полка — опустить на рейки → Упоры батарей — сверху → Упоры — на полку (за B2 и перед B4) → B2 — сверху → B2 — с прохода в «окно» (место B3) → B2 — к заднему упору; B4 — сверху → B4 — с прохода в «окно» (место B3) → B4 — к переднему упору; B3 — сверху → B3 — с прохода на место → Поставить поперечины кровати #1–#3 → Положить настил → Положить матрас
    ▶ 1 «28 Положить матрас» — вверх 1500 мм:
        ⓘ «Mattress» (BedMattress): уже в исходном положении задевает кузов — «Body rail driver Z=980 #1» (Rail_pY_z0980_s1)
    ▶ 2 «27 Положить настил» — вверх 1200 мм:
        ⓘ «Bed deck» (BedDeck): через 93 мм из 1200 выходит за кузов («Body rail driver Z=980 #1» (Rail_pY_z0980_s1))
    ▶ 3 «26 Поставить поперечины кровати #1–#3» — вверх 1200 мм:
        ⓘ «Bed crossbar #1» (BedCross_1): через 832 мм из 1200 выходит за кузов («Body rail driver Z=1700 #1» (Rail_pY_z1700_s1))
        ⓘ «Bed crossbar #2» (BedCross_2): через 832 мм из 1200 выходит за кузов («Body rail driver Z=1700 #1» (Rail_pY_z1700_s1))
        ⓘ «Bed crossbar #3» (BedCross_3): через 832 мм из 1200 выходит за кузов («Body rail driver Z=1700 #1» (Rail_pY_z1700_s1))
    ▶ 4 «25 B3 — с прохода на место» — к борту водителя 300 мм: свободно (1 дет.)
    ▶ 5 «24 B4 — к переднему упору; B3 — сверху» — детали в разные стороны, 1500 мм: свободно (2 дет.); в конце хода ближе всего: 10 мм — «Battery B4» (Battery_B4) ↔ «Battery B2» (Battery_B2)
    ▶ 6 «23 B4 — с прохода в «окно» (место B3)» — к борту водителя 300 мм: свободно (1 дет.)
    ▶ 7 «22 B2 — к заднему упору; B4 — сверху» — детали в разные стороны, 1500 мм: свободно (2 дет.); в конце хода ближе всего: 32 мм — «Battery B2» (Battery_B2) ↔ «Arch pad 1» (BankArchPad_1)
    ▶ 8 «21 B2 — с прохода в «окно» (место B3)» — к борту водителя 300 мм: свободно (1 дет.)
    ▶ 9 «20 B2 — сверху» — вверх 1500 мм: свободно (1 дет.)
    ▶ 10 «19 Упоры — на полку (за B2 и перед B4)» — к борту водителя 300 мм: свободно (2 дет.)
    ▶ 11 «18 Упоры батарей — сверху» — вверх 1500 мм: свободно (2 дет.); в конце хода ближе всего: 150 мм — «Battery stop (rear)» (BankStop_ShelfRear) ↔ «Rib X=160» (Rib_x0160)
    ▶ 12 «17 Полка — опустить на рейки» — поворот -41°: свободно (1 дет.); в конце хода ближе всего: 89 мм — «Battery shelf» (BankShelf) ↔ «Rear door pillar passenger» (Pillar_Rear_nY)
    ▶ 13 «16 Полка — сверху, под наклоном 41°» — вверх 1550 мм:
        ⓘ «Battery shelf» (BankShelf): через 297 мм из 1550 выходит за кузов («Rib X=160» (Rib_x0160))
    ▶ 14 «15 L-пластины — под рейки и поперечины» — к борту водителя 300 мм: свободно (4 дет.); в конце хода ближе всего: 81 мм — «L-plate Rear_Wall» (BankLPlate_Rear_Wall) ↔ «Slide leg passenger 1» (Drawer_Leg_passenger_1)
    ▶ 15 «14 Поперечины этажерки и L-пластины — сверху» — вверх (наклонно: 0.00, 0.03, 1.00) 1550 мм:
        ⓘ «Rack crossbar Rear» (BankCross_Rear): через 1188 мм из 1550 выходит за кузов («Body rail passenger Z=1700 #1» (Rail_nY_z1700_s1))
        ⓘ «Rack crossbar Front» (BankCross_Front): через 605 мм из 1550 выходит за кузов («Rib X=1818» (Rib_x1818))
        ⓘ «L-plate Front_Wall» (BankLPlate_Front_Wall): через 1365 мм из 1550 выходит за кузов («Rib X=1818» (Rib_x1818))
        ⓘ «L-plate Front_Inner» (BankLPlate_Front_Inner): через 1372 мм из 1550 выходит за кузов («Rib X=1818» (Rib_x1818))
        остальные свободно: BankLPlate_Rear_Wall, BankLPlate_Rear_Inner
    ▶ 16 «13 Винты M5: рейка прохода ↔ ножки #1, #2» — к борту пассажира 100 мм: свободно (2 дет.); в конце хода ближе всего: 45 мм — «Rail screw M5 Leg2» (BankRailScrew_Leg2) ↔ «Wheel arch passenger» (WheelArch_nY)
    ▶ 17 «12 Рейка прохода — на стойки P3f и переднюю, вплотную к ножкам ящика; винты M5 — сверху» — вверх 1550 мм:
        ⓘ «Rack rail (aisle side)» (BankRail_Inner): через 1274 мм из 1550 выходит за кузов («Rib X=160» (Rib_x0160))
        ⓘ «Rail screw M5 Leg1» (BankRailScrew_Leg1): через 1198 мм из 1550 выходит за кузов («Body rail passenger Z=1700 #1» (Rail_nY_z1700_s1))
        ⓘ «Rail screw M5 Leg2» (BankRailScrew_Leg2): через 1198 мм из 1550 выходит за кузов («Body rail passenger Z=1700 #1» (Rail_nY_z1700_s1))
        остальные свободно: BankRailScrew_P3f, BankRailScrew_Front
    ▶ 18 «11 Ножки ящика #1, #2 со скобами, стойки P3f и передняя с пластинами» — вверх 2000 мм: свободно (8 дет.)
    ▶ 19 «10 Клин B1 ↔ арка» — к борту водителя 350 мм: свободно (1 дет.); в конце хода ближе всего: 97 мм — «Wedge B1 / arch» (BankWedge_B1Arch) ↔ «Floor ridge #4» (FloorCorrugation_y_0586)
    ▶ 20 «09 B1 — на пол между D-стойкой и аркой» — к борту водителя 350 мм: свободно (1 дет.); в конце хода ближе всего: 0 мм — «Battery B1» (Battery_B1) ↔ «Wedge B1 / arch» (BankWedge_B1Arch)
    ▶ 21 «08 B1 и клин — сверху в проход» — вверх 2000 мм: свободно (2 дет.)
    ▶ 22 «07 Резина — между аркой и рейкой» — к борту водителя 250 мм: свободно (2 дет.)
    ▶ 23 «06 Болты M8: рейка ↔ стойки кровати P1, Pf» — к борту водителя 350 мм: свободно (2 дет.)
    ▶ 24 «05 Рейка у борта — к стойкам кровати P1, Pf» — к борту водителя 250 мм: свободно (1 дет.); в конце хода ближе всего: 0 мм — «Rack rail (wall side)» (BankRail_Wall) ↔ «Arch pad 1» (BankArchPad_1)
    ▶ 25 «04 Рейка у борта, болты, резина — сверху в проход» — вверх 1600 мм:
        ⓘ «Rack rail (wall side)» (BankRail_Wall): через 1340 мм из 1600 выходит за кузов («Rib X=1818» (Rib_x1818))
        остальные свободно: BankRailBolt_P1, BankRailBolt_Pf, BankArchPad_1, BankArchPad_2
    ▶ 26 «03 Снять поперечины кровати #1–#3» — вниз 1200 мм:
        ⓘ «Bed crossbar #1» (BedCross_1): через 287 мм из 1200 выходит за кузов («Body rail driver Z=1700 #1» (Rail_pY_z1700_s1))
        ⓘ «Bed crossbar #2» (BedCross_2): через 287 мм из 1200 выходит за кузов («Body rail driver Z=1700 #1» (Rail_pY_z1700_s1))
        ⓘ «Bed crossbar #3» (BedCross_3): через 287 мм из 1200 выходит за кузов («Body rail driver Z=1700 #1» (Rail_pY_z1700_s1))
    ▶ 27 «02 Снять настил» — вниз 1200 мм:
        ⓘ «Bed deck» (BedDeck): через 124 мм из 1200 выходит за кузов («Rib X=160» (Rib_x0160))
    ▶ 28 «01 Снять матрас» — вниз 1500 мм:
        ⓘ «Mattress» (BedMattress): через 442 мм из 1500 выходит за кузов («Rib X=160» (Rib_x0160))
  fridge — animation/sequences/fridge.py: шагов 1, деталей 1
    порядок сборки (обратный разборке): Холодильник — выдвинуть в проход
    ▶ 1 «Холодильник — выдвинуть в проход» — к борту пассажира 400 мм: свободно (1 дет.)
  lower_drawer — animation/sequences/lower_drawer.py: шагов 1, деталей 7
    порядок сборки (обратный разборке): Нижний ящик — выкатить вперёд
    ▶ 1 «Нижний ящик — выкатить вперёд» — вперёд, к кабине 900 мм: свободно (7 дет.); в конце хода ближе всего: 7 мм — «Lower drawer (rolls forward)» (Drawer_Lower) ↔ «Shower Door hinge 1» (Shower_DoorHinge_1)
  monitor — animation/sequences/monitor.py: шагов 2, деталей 23
    порядок сборки (обратный разборке): Рама монитора — открыть до магнита (88°, экран вперёд) → Откидная столешница — поднять на 90° (вровень со столешницей)
    ▶ 1 «Откидная столешница — поднять на 90° (вровень со столешницей)» — поворот -90°: свободно (3 дет.)
    ▶ 2 «Рама монитора — открыть до магнита (88°, экран вперёд)» — поворот +88°:
        · «Magnet steel strike» (MonitorMagnetStrike_Open): не твёрдое тело — не проверяется
        остальные свободно: MonitorFrame_HingeStile, MonitorFrame_FarStile, MonitorFrame_ArmBottom, MonitorFrame_ArmVesaBottom, MonitorFrame_ArmVesaTop, MonitorFrame_Bracket_1, MonitorFrame_Bracket_2, MonitorFrame_Bracket_3, MonitorFrame_Bracket_4, MonitorFrame_Bracket_5, MonitorFrame_Bracket_6, MonitorVesaScrew_1, MonitorVesaScrew_2, MonitorVesaScrew_3, MonitorVesaScrew_4, MonitorHingeLeaf_1, MonitorHingeLeaf_2, Monitor_24, MonitorLatchFolded
  shower_door — animation/sequences/shower_door.py: шагов 2, деталей 2
    порядок сборки (обратный разборке): Торцевая створка — сложить внутрь на 90° → Дверь душа — открыть на 90° наружу
    ▶ 1 «Дверь душа — открыть на 90° наружу» — поворот -90°: свободно (1 дет.); в конце хода ближе всего: 9 мм — «Shower door (acrylic, hinged on rear wall)» (Shower_Door) ↔ «Cabinet passenger 4 door» (CabPass_4_Door)
    ▶ 2 «Торцевая створка — сложить внутрь на 90°» — поворот -90°: свободно (1 дет.); в конце хода ближе всего: 4 мм — «Shower end panel (acrylic, folds to side wall)» (Shower_DoorEnd) ↔ «Shower side wall» (Shower_WallBack)
  toilet — animation/sequences/toilet.py: шагов 1, деталей 7
    порядок сборки (обратный разборке): Туалет на платформе — выкатить в душ
    ▶ 1 «Туалет на платформе — выкатить в душ» — назад, к задним дверям 400 мм:
        ⚠ «Rear wheel A» (Toilet_Wheel_RA): свободный ход 400 мм из 400 — дальше «Shower pan RecPro 36x24x5″» (Shower_PanRect)
        ⚠ «Rear wheel W» (Toilet_Wheel_RW): свободный ход 400 мм из 400 — дальше «Shower pan RecPro 36x24x5″» (Shower_PanRect)
        остальные свободно: Toilet_Platform, Toilet_PlatformDam, Toilet_Camco, Toilet_Wheel_FA, Toilet_Wheel_FW
  upper_drawer — animation/sequences/upper_drawer.py: шагов 2, деталей 6
    порядок сборки (обратный разборке): Откидной борт — откинуть назад на 90° → Верхний ящик — выдвинуть назад
    ▶ 1 «Верхний ящик — выдвинуть назад» — назад, к задним дверям 1118 мм:
        · «SUP bag picture (top)» (Drawer_Upper_BagPicture): не твёрдое тело — не проверяется
        остальные свободно: Drawer_Upper, Drawer_Upper_Tailgate, Drawer_Upper_TailgateHinge, Drawer_Upper_Bag
    ▶ 2 «Откидной борт — откинуть назад на 90°» — поворот -90°: свободно (1 дет.)
  Итого: шагов 37 — свободно 24, ⚠ упирается 1, ⓘ выходит за кузов 10, прочее 2
```
