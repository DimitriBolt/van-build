# Рисунки проекта (последние версии)

Все чертежи и виды строятся **из модели** `van_v0.py` — после любого изменения модели:

```bash
tools/make_docs.sh
# на M6800 (AppImage):
FREECADCMD="$HOME/Applications/FreeCAD.AppImage --console" FREECAD="$HOME/Applications/FreeCAD.AppImage" tools/make_docs.sh
```

Скрипт: `tools/photo_corners_2026-11-06.py` (точки с фото задних углов → `docs/rear_corners_points.json`) →
`tools/export_drawing_data.py` (FreeCAD → `docs/drawing_data.json`) → `tools/drawings/*.py`
(python3 + matplotlib → 2D-чертежи) → `tools/render_views.py` (FreeCAD GUI → `docs/renders/`,
и `van_v0.FCStd` с цветами). Размеры на чертежах — в дюймах, от чистового пола (верх фанеры).

## 2D-чертежи

Варианты бака для воды — переключатель `WATER_VARIANT` в `vanmodel/params.py`; чертёж и виды варианта обновляются,
только когда он включён (остальные — последняя версия). Все варианты целиком, с цветами — `van_v0_T4320.FCStd`, `van_v0_T4100.FCStd` и
`van_v0_T3500.FCStd` в корне репозитория (открыть в FreeCAD все: File → Open — будут вкладки). Требования и результаты — `REQUIREMENTS.md`.


| Файл | Что | Описание |
|---|---|---|
| `rear_corners_drawing.png` | задние углы у пола: арка ↔ D-стойка, оба борта — точки с 4 фото сверху + модель, таблица зазоров | §1f |
| `battery_bank_drawing.png` | этажерка на 4 батареи (B1 на полу + полка над аркой на 3) и электрика рядом: MPPT, DC-DC, шины, трассы кабелей | `FURNITURE_MEMORY.md` §1h, §1i |
| `mockup_battery_rack.png` | **макет этажерки из деревянных реек 20×20**: номера, названия как в модели (Label), длины; рисуется из `van_v1_rect_pan.FCStd` без FreeCAD — `python3 tools/drawings/mockup_battery_rack.py` | — |
| `water_tank_T4320_drawing.png` | **вариант (активен):** бак T-4320 (43 gal) на полу рядом с водительской аркой, вплотную к задней двери, прямо на пол (коврик), верх вровень с полкой батарей | §1l |
| `water_tank_T4100_drawing.png` | **вариант:** бак T-4100 (41 gal) на полу рядом с водительской аркой, поддон, верх вровень с полкой батарей: сверху, вид на борт, разрез | §1k |
| `water_tank_T3500_drawing.png` | **вариант:** бак T-3500 (35 gal) на полке над водительской аркой, сдвинут к D-стойке: сверху, вид на борт, разрез по ремню | §1j |
| `strut_orientation_drawing.png` | strut: где спинка (овалы через 2″) и где паз — сечения всех узлов | Правила соединений strut |
| `wall_cabinets_drawing.png` | шкафчики под потолком (пассажирский борт, над изголовьем) + откидная столешница | §1o |
| `trunk_drawing.png` | багажник под кроватью: 2 ящика на SLIDEWAY + полка над баком + хребет — 2 разреза, вид сбоку, план | §1n |
| `shower_kitchen_drawing.png` | душ-сектор 32″ с газовым нагревателем + кухня в 2 секции (вогнутый торец) + локер пропана под кроватью: вид на борт, план, 4 разреза | §1e, §1m |

## 3D-виды (`renders/`)

| Файл | Вид |
|---|---|
| `iso_with_skin.png`, `iso_frame.png` | весь фургон: со сканом кузова и только каркас |
| `top_frame.png`, `from_rear_doors.png` | сверху; от задних дверей |
| `bed_iso.png`, `bed_passenger_wall.png` | кровать крупно; пассажирский борт изнутри |
| `bank_3d.png`, `bank_wall_view.png`, `bank_top.png` | этажерка на 4 батареи |
| `tank_T4320_3d.png`, `…_wall_view.png`, `…_top.png` | бак T-4320 на полу (вариант) |
| `tank_T4100_3d.png`, `…_wall_view.png`, `…_top.png` | бак T-4100 на полу (вариант) |
| `tank_T3500_3d.png`, `…_wall_view.png`, `…_top.png` | бак T-3500 на полке (вариант) |
| `galley_3d.png`, `galley_wall_view.png`, `galley_top.png` | душ + мини-кухня |
| `cabinets_3d.png`, `kitchen_flap.png`, `kitchen_flap_open.png` | шкафчики под потолком; откидная столешница сложена / разложена |
| `trunk_from_rear.png`, `trunk_3d.png`, `trunk_fwd_3d.png` | багажник: 2 ящика (закрыты + выдвинуты-призраки) и полка — от задних дверей; сзади-сверху; спереди-сверху (без щита) |
| `shower_rear_wall.png`, `propane_3d.png` | задняя стенка душа с нагревателем (из кабины назад); локер пропана под кроватью (щит снят) |

## Архив (`archive/`)

Аналитические рисунки, по которым принимались решения; **не обновляются** (числа — по модели на дату в имени).

| Файл | Что |
|---|---|
| `2026-11-05_battery_pocket_plan.png`, `…plan2.png` | влезет ли батарея между аркой и D-стойкой (варианты) |
| `2026-11-05_battery_option1.png` | выбранный вариант 1 — батарея внутрь от стойки кровати, задом в D-стойку |
| `2026-11-06_battery_rack_front_drawing.png` | передний блок у сдвижной двери (заменён 2026-11-07) |
| `2026-11-07_battery_rack_drawing.png` | задний блок «2 батареи одна над другой» (заменён единой этажеркой 2026-11-07) |
| `2026-11-07_water_tank_torva_drawing.png`, `2026-11-07_tank_torva_*.png` | бак TORVA 33 gal у водительской арки на подставке (заменён T-3500 2026-11-07; модель — git-коммит `a2906da`) |

Скрипты архива — `tools/drawings/archive/`.

## Анимации → модель

`animation_report.md` (van_v0) и `animation_report_<модель>.md` (другие модели, например `van_v1_rect_pan`) — отчёт последней сборки: ходы деталей и порядок сборки из анимаций, проверенные на модели
(пишет `vanmodel/motion.py` при каждой сборке; описание — `animation/README.md`).

## Багажник на крыше и солнечные панели (`renders/roof_*.png`, 2026-11-20)

Из `van_v1_rect_pan.FCStd`: `xvfb-run -a freecad tools/render_roof.py` (на M6800 — `~/Applications/FreeCAD.AppImage tools/render_roof.py`).

| Файл | Вид |
|---|---|
| `roof_iso_with_skin.png`, `roof_iso_driver.png` | фургон (скан) + багажник и 9 панелей: с пассажирской и с водительской стороны |
| `roof_top.png` | сверху: 3 × 3 панели, разрыв над дымоходом, рейки, кронштейны |
| `roof_side.png` | с водительского борта: высота над крышей, свес над кабиной, дымоход |
| `roof_iso.png`, `roof_frame_iso.png` | только багажник — с панелями и без |
| `roof_mount_detail.png` | средний штырь: кронштейн BSWAN, 2 яруса рейки, пластины, уголки поперечины |
| `roof_splice_detail.png` | стык нижнего яруса рейки: соединитель в пазу + пластины |
| `roof_flue_detail.png` | колпак дымохода в разрыве между рядами панелей |

