# -*- coding: utf-8 -*-
"""Отделка готового документа: короткие подписи (Label / Label2), ссылки «где купить», скрытые по умолчанию
слои, начальный 3D-вид, сохранение .FCStd."""

import os
import re

from .common import SAVE_PATH, _INTENDED
from .strut import apply_strut_profiles

# Начальный 3D-вид (Dimitri сохранил «приятный угол», коммит 52f931d) — ставится перед сохранением .FCStd
VIEW_CAMERA = """OrthographicCamera {
  viewportMapping ADJUST_CAMERA
  position 2703.6345 -179.83566 913.30084
  orientation 0.92288774 0.24093212 0.30038264  1.461176
  nearDistance -2261.1165
  farDistance 2575.0374
  aspectRatio 1
  focalDistance 1
  height 2919.8276

}
"""

# 2026-11-08 (Dimitri): по умолчанию скрыты — обшивка #2, каркас, проёмы дверей (сейчас с ними не работаем, мешают
# видеть остальное). Включаются глазиком в дереве. Рендеры (tools/render_views.py) это не трогает: VAN_HIDE_ON_SAVE=0.
HIDE_ON_SAVE = ["Scan_Skin_Body", "Frame", "Openings"]


def hide_default(doc):
    if os.environ.get("VAN_HIDE_ON_SAVE", "1") == "0":
        return

    def _hide(o):
        try:
            o.Visibility = False
        except Exception:
            pass
        vo = getattr(o, "ViewObject", None)
        if vo is not None:
            try:
                vo.Visibility = False
            except Exception:
                pass
        for c in getattr(o, "Group", []) or []:
            _hide(c)
    for n in HIDE_ON_SAVE:
        o = doc.getObject(n)
        if o is not None:
            _hide(o)


# Заметки Dimitri в Label2 (из его .FCStd) — сохраняются при пересборке, идут в начало Label2
USER_NOTES = {
    "BankRail_Wall": "Резать 1-ой!! Эта рейка задаёт высоту ножек этажерки. Поесле неё можно-нужно напрезать 2(а лучше 4) "
                     "ножки. Нужно учесть высоту всего, что стоит на 1-м этаже: Wheel arc, Water tank, Propan locker, туалет! "
                     "Рейка должна выдерживать Все !! батареи: 60-80 кг!",
}

# 2026-11-07 (Dimitri): в Label — только короткое название, описание — в Label2
_LABEL_SEPS = (" — ", ": ", " (", ", ", "; ")


# ─── Где купить (2026-11-11, Dimitri): у каждой детали — свойство BuyURL (группа «Покупка»), App::PropertyString ───
# Ключ — obj.Name, значение — ссылка на магазин. Пустое поле = ссылки пока нет (добавлять сюда).
BUY_URLS = {
    "Toilet_Camco": "https://a.co/d/0fEaEKEz",        # туалет SEAFLO 2.6 gal (Amazon B07ZPC4C9N)
    r"Toilet_Wheel_\w+": "https://a.co/d/02nt85Aa",   # колёсики 1″ неповоротные, высота 1.15″ (Amazon B0CHFSQHRP)
    "WaterTank_Rect": "https://www.classacustoms.com/water-tank-list.html",   # Class A Customs T-3300 (страница списка; заказ — у производителя)
    r"Shelf_(Arm|Lip)_\w+": "https://www.amazon.com/dp/B0F83QJV1M",           # тот же профиль SeekLiny 2020
    r"Shelf_Column_Front": "https://www.amazon.com/dp/B0F83QJV1M",
    r"Shelf_Gusset_\w+": "https://www.amazon.com/s?k=2020+T+slot+corner+bracket+gusset",   # поиск Amazon
    r"Shower_Door(End)?": "https://www.amazon.com/s?k=clear+acrylic+sheet+1%2F4+inch+cast",   # акрил 1/4″, резать по размеру
    r"Shower_Door(End)?Hinge_\d": "https://www.amazon.com/s?k=acrylic+glass+door+clamp+hinge+stainless",
    "Drawer_Upper_TailgateHinge": "https://www.amazon.com/s?k=stainless+piano+hinge+48+inch",   # рояльная петля, режется по длине
    "Propane_LockerLid": "https://www.amazon.com/s?k=clear+acrylic+sheet+1%2F8+inch+cast",   # акрил 1/8″ — крышка локера
    r"Bank(Rail_(Wall|Inner)|Post_P3f|Cross_(Rear|Front))": "https://www.amazon.com/dp/B0F83QJV1M",   # V-Slot 2020 SeekLiny (рейки/стойки/поперечины этажерки)
        r"BankLPlate_\w+": "https://www.amazon.com/s?k=2020+L+shape+joining+plate+5+hole+aluminum+extrusion",
    r"BankBracket_\w+": "https://www.amazon.com/s?k=2020+aluminum+extrusion+corner+bracket+20x28+T+nut+M5+kit",
    r"BankRailScrew_\w+": "https://www.amazon.com/s?k=M5+T+slot+drop+in+nut+M5x30+screw+2020+extrusion",
    r"BankRailBolt_\w+": "https://www.amazon.com/s?k=M8x80+hex+bolt+zinc+plated+class+8.8+nut+washer",
    r"BedPostClamp_\w+": "https://www.amazon.com/s?k=M8x60+hex+bolt+zinc+plated+class+8.8+nylon+lock+nut+washer",
    r"Drawer_Leg_\w+": "https://www.amazon.com/dp/B0F83QJV1M",      # SeekLiny 10Pcs V Slot 2020 Aluminum Extrusion 2440mm (ASIN B0F83QJV1M), $149.99
    "Shower_PanRect": "https://a.co/d/09SdfkLC",      # поддон RecPro RP-SP-3624 36×24×5″, Right Drain (Amazon B089DJX71P)
    # рама монитора (2026-11-26)
    r"MonitorHinge(Leaf)?_\d": "https://www.amazon.com/dp/B0F957JTDV",   # BLCCLOY 8 петель 2020 (цинк) + 4 ручки (ручки не ставим)
    r"Monitor(Jamb_(Rear|Front)|Frame_(HingeStile|FarStile|ArmBottom|ArmVesaTop|ArmVesaBottom)|Stop)|GalleyPost_Rear": "https://www.amazon.com/dp/B0F83QJV1M",
    r"Monitor(Frame_Bracket_\d|StopBracket)|GalleyPostFoot_Rear_\d": "https://www.amazon.com/s?k=2020+aluminum+extrusion+corner+bracket+20x20+T+nut+M5+kit",
    r"MonitorJambBolt_\d|GalleyPostBolt_Rear": "https://www.amazon.com/s?k=M8x50+hex+bolt+zinc+plated+class+8.8+nut+washer",
    r"MonitorVesaScrew_\d": "https://www.amazon.com/s?k=M4x30+button+head+screw+stainless+monitor+VESA",
    r"MonitorLatchFolded(_Keeper)?": "https://www.amazon.com/s?k=small+toggle+draw+latch+stainless+steel+1.5+inch",
    "MonitorMagnet_Open": "https://www.amazon.com/s?k=20mm+x+6mm+neodymium+cup+magnet+countersunk+hole",
    "MonitorMagnetStrike_Open": "https://www.amazon.com/s?k=2020+aluminum+extrusion+drop+in+T+nut+M4+steel",
    # ── багажник на крыше и панели (2026-11-20) ──
    r"SolarPanel_R\dC\d(_Frame)?": "https://www.amazon.com/dp/B0FFGWN782",   # Rvpozwer 100W 18BB N-Type, 10 шт.
    r"RoofMount(Rubber)?_\w+": "https://www.amazon.com/dp/B0D9VN67HN",        # BSWAN Van Roof Rack Mount Kit, 6 шт.
    r"RoofRail_\w+": "https://www.amazon.com/dp/B0CLH49RGM",                 # CtopoGo V-Slot 2040, 2000 мм, 4 шт. (2026-11-29)
    r"RoofCross_\w+": "https://www.amazon.com/dp/B0F83QJV1M",                # SeekLiny V-Slot 2020, 2440 мм, 10 шт.
    r"RoofSplicePlate_\w+": "https://www.amazon.com/s?k=2020+aluminum+extrusion+straight+joining+plate+4+hole",
    r"RoofSplice_\w+": "https://www.amazon.com/dp/B0CFVB9266",                # BLCCLOY 2020 straight connector 100 мм, 10 шт.
    r"RoofCrossBracket_\w+": "https://www.amazon.com/s?k=2020+corner+bracket+20x28+M5+T+nut+screw+20+sets",
    r"RoofTiePlate_\w+": "https://www.amazon.com/s?k=2020+2+hole+straight+joining+plate+40x18",
    r"RoofCrossBolt_\w+": "https://www.amazon.com/s?k=M5x35+button+head+ISO+7380+screw+zinc",
    "RoofFlueBoard": "https://www.homedepot.com/s/3%2F4%20in.%20marine%20plywood",   # фанера 3/4″ marine / exterior
}


def apply_buy_urls(doc):
    """Всем деталям — свойство BuyURL; заполняется из BUY_URLS (ключ — obj.Name или регулярное выражение на всё имя)."""
    for o in doc.Objects:
        if not o.isDerivedFrom("Part::Feature"):
            continue
        if "BuyURL" not in o.PropertiesList:
            o.addProperty("App::PropertyString", "BuyURL", "Покупка", "Где купить (ссылка на магазин)")
        url = BUY_URLS.get(o.Name)
        if url is None:
            url = next((u for k, u in BUY_URLS.items() if re.fullmatch(k, o.Name)), "")
        o.BuyURL = url


# ─── 2026-11-11 (Dimitri): Label — по-английски (короткое название), Label2 — описание по-русски ───
# (регулярное выражение на всё obj.Name, английская подпись; {1}, {2}… — группы; числа — без ведущих нулей).
# Детали, которых здесь нет, получают подпись из obj.Name («BankRail_Wall» → «Bank Rail Wall»).
EN_LABELS = [
    (r"Scan_Skin", "Body skin (scan)"), (r"Scan_Skin_Body", "Body skin (scan) #2"),
    (r"Frame", "Body frame"), (r"Ribs", "Ribs"), (r"Rib_x(\d+)", "Rib X={1}"),
    (r"Longitudinals", "Body rails along X"), (r"Rail_(pY|nY)_z(\d+)_s(\d)", "Body rail {1} Z={2} #{3}"),
    (r"CorrugatedFloor", "Corrugated floor"), (r"FloorCorrugation_y_(\d+)", "Floor ridge"),
    (r"Pillars", "Door opening pillars"), (r"Pillar_B_slider", "B-pillar (sliding door)"),
    (r"Pillar_Rear_(pY|nY)", "Rear door pillar {1}"),
    (r"HoleMarkers", "Rib mounting points"), (r"Hole_(pY|nY)_x(\d+)_z(\d+)", "Mount point {1} X={2} Z={3}"),
    (r"FactoryThreadedMounts", "Factory threaded points"),
    (r"FactoryThread_(pY|nY)_([a-z]+)_x\d+_z\d+", "Factory thread {1} {2}"),
    (r"FloorBuildup", "Floor"), (r"Floor_XPS", "Floor XPS insulation"), (r"Floor_Plywood", "Floor plywood 1/2″"),
    (r"WheelArches", "Wheel arches"), (r"WheelArch_(pY|nY)", "Wheel arch {1}"),
    (r"DPillars", "D-pillars at floor"), (r"DPillarFace_(pY|nY)_ref", "D-pillar {1}"),
    (r"BodyReliefValves", "Body pressure relief valve"), (r"BodyReliefValve_(pY|nY)", "Pressure relief valve {1}"),
    # кровать
    (r"Bed_StrutFrame", "Bed"), (r"BedPostPlate_(pY|nY)_(rear|front)", "Bed post plate {1} {2}"),
    (r"BedPostBodyBolt_(pY|nY)_(rear|front)", "Bed post body bolt {1} {2}"),
    (r"BedPost_(pY|nY)_(rear|front)_2", "Bed post {1} {2} (2nd half)"),
    (r"BedPostClamp_(pY|nY)_(rear|front)_(\d)", "Post clamp bolt M8 {1} {2} #{3}"),
    (r"BedPost_(pY|nY)_(rear|front)", "Bed post {1} {2}"), (r"BedSideRail_(pY|nY)", "Bed side rail {1}"),
    (r"BedCross_(\d)", "Bed crossbar #{1}"), (r"BedDeck", "Bed deck"), (r"BedMattress", "Mattress"),
    (r"BedWallLedger2x4", "Wall ledger 2x4"), (r"BedWallPanel", "Wall plywood above deck"),
    # этажерка батарей и электрика
    (r"BatteryBank", "Battery rack (4 x 150 Ah)"), (r"Battery_B(\d)", "Battery B{1}"),
    (r"BankPostPlate_(\w+)", "Rack post plate {1}"), (r"BankPost_(\w+)", "Rack post {1}"),
    (r"BankRailBolt_(\w+)", "Rail bolt M8 {1}"),
    (r"BankRailScrew_(\w+)", "Rail screw M5 {1}"), (r"BankJoinPlate_(\w+)", "Joining plate {1}"),
    (r"BankLPlate_(\w+)", "L-plate {1}"), (r"BankBracket_(\w+)", "Corner bracket {1}"), (r"BankRail_Wall", "Rack rail (wall side)"),
    (r"BankRail_Inner", "Rack rail (aisle side)"), (r"BankCross_(Rear|Front)", "Rack crossbar {1}"),
    (r"BankShelf", "Battery shelf"), (r"BankStop_ShelfRear", "Battery stop (rear)"),
    (r"BankStop_ShelfFront", "Battery stop (front)"), (r"BankWedge_B1Arch", "Wedge B1 / arch"),
    (r"BankArchPad_(\d)", "Arch pad {1}"), (r"BankHolddown_B1", "B1 hold-down"),
    (r"Electrical", "Electrical at batteries"), (r"Elec_Board", "Electrical board"),
    (r"Elec_MPPT", "MPPT solar controller"), (r"Elec_DCDC", "DC-DC charger 60 A"), (r"Elec_FuseBlock", "Fuse block"),
    (r"Elec_BusPos", "Busbar +"), (r"Elec_BusNeg", "Busbar −"), (r"Elec_GroundStud", "Ground stud"),
    (r"Cable_batteries", "Battery cable harness"), (r"Cable_alternator", "Alternator cable"),
    (r"Cable_solar", "Solar cable"), (r"Cable_ground", "Ground cable"),
    # бак воды
    (r"TankFloor", "Water tank"), (r"TankFloor_Mat", "Rubber mat under tank"), (r"WaterTank_(\w+)", "Water tank {1}"),
    (r"TankFloor_Fitting_(\d)", "Tank fitting {1}"), (r"TankFloor_Cleat_(\w+)", "Tank cleat 2x2 ({1})"),
    (r"TankFloor_ArchSpacer_(\d)", "Arch spacer {1}"), (r"TankFloor_Strap_(\d)", "Tank strap {1}"),
    (r"TankFloor_Anchor_(\w+)", "Strap anchor {1}"), (r"Water_Pump12V", "Water pump 12V + filter"),
    # душ, туалет
    (r"Shower", "Shower"), (r"Shower_Pan", "Shower pan 32x32x4″"), (r"Shower_Drain", "Shower drain"),
    (r"Shower_DrainTrap", "Drain trap 1-1/2″"), (r"Shower_WallRear", "Shower rear wall"),
    (r"Shower_DripLedge", "Drip ledge"), (r"Shower_CurtainLower", "Lower curtain"),
    (r"Shower_WallBack", "Shower side wall"), (r"Shower_GasHeater", "Gas water heater Camplux"),
    (r"Shower_GasHeater_Knob(\d)", "Heater knob {1}"), (r"Shower_Flue", "Heater flue 3″"),
    (r"Shower_FlueCap", "Flue roof cap"), (r"Shower_FlueThimble", "Flue ceiling thimble"),
    (r"Shower_Ceiling", "Shower ceiling"), (r"Shower_Door", "Shower door (acrylic, hinged on rear wall)"), (r"Shower_Door_Open", "Shower door open 90°"), (r"Shower_DoorEnd", "Shower end panel (acrylic, folds to side wall)"), (r"Shower_DoorEnd_Folded", "Shower end panel folded"), (r"Shower_(Door|DoorEnd)Hinge_(\d)", "Shower {1} hinge {2}"),
    (r"Shower_Head", "Shower head"), (r"Shower_ExhaustFan", "Exhaust fan 12V"),
    (r"WaterTankRect", "Water tank"), (r"WaterTank_Fitting_(\d)", "Tank fitting {1}"), (r"WaterTank_Rect", "Water tank Class A T-3300 33 gal"),
    (r"ArchShelf", "Arch shelf"), (r"Shelf_Arm_(\d)_(\d)", "Shelf arm {1}.{2}"), (r"Shelf_Gusset_(\d)_(\d)", "Shelf gusset {1}.{2}"),
    (r"Shelf_Board_(\d)", "Shelf board {1}"), (r"Shelf_Lip_Inner_(\d)", "Shelf lip inner {1}"), (r"Shelf_Lip_Front_(\d)", "Shelf lip front {1}"),
    (r"Shelf_Lip_Rear_(\d)", "Shelf lip rear {1}"), (r"Shelf_Column_Front", "Shelf front column"),
    (r"Drawers", "Drawers"), 
    (r"Drawer_Upper_BagPicture", "SUP bag picture (top)"), (r"Drawer_Upper_Bag", "SUP bag Genreen (in upper drawer)"), (r"Drawer_Upper_Tailgate", "Upper drawer tailgate (drop-down rear wall)"), (r"Drawer_Upper_TailgateHinge", "Upper drawer tailgate hinge"),
    (r"Drawer_Upper", "Upper drawer (slides rearward)"), (r"Drawer_Lower", "Lower drawer (rolls forward)"),
    (r"Drawer_Slide_(\w+)", "Drawer slide {1}"), (r"Drawer_Hanger_(\w+)_(\d)", "Slide hanger {1} {2}"), (r"Drawer_Leg_(\w+)_(\d)", "Slide leg {1} {2}"),
    (r"Drawer_Wheel_(\w)(\d)", "Drawer caster {1}{2}"),
    (r"Shower_PanRect", "Shower pan RecPro 36x24x5″"), (r"Shower_PanCutSeal", "Pan cut seal (dam)"),
    (r"Kitchen_WallPanel", "Kitchen wall panel"),
    (r"Toilet_Plate", "Toilet floor plate"), (r"Toilet_Platform", "Toilet platform"),
    (r"Toilet_Wheel_F(\w)", "Front wheel {1}"), (r"Toilet_Wheel_R(\w)", "Rear wheel {1}"),
    (r"Toilet_PlatformDam", "Platform dam"), (r"Toilet_Camco", "Toilet SEAFLO 2.6 gal"),
    # кухня
    (r"Kitchen", "Kitchen"), (r"Kitchen_Carcass", "Kitchen carcass"), (r"Kitchen_Plinth", "Kitchen plinth"),
    (r"Kitchen_Countertop", "Countertop 1″"), (r"Kitchen_Sink", "Bar sink 10x10″"), (r"Kitchen_Faucet", "Faucet"),
    (r"Kitchen_Kettle", "Electric kettle"), (r"Kitchen_Outlet", "Outlet 120V + USB"),
    # рама монитора (2026-11-26)
    (r"MonitorMount", "Monitor swing frame"), (r"GalleyPost_Front", "Galley post (front)"),
    (r"GalleyPostPlate_Front", "Galley post plate"), (r"MonitorJamb_(Rear|Front)", "Monitor jamb {1}"),
    (r"MonitorJambBolt_(\d)", "Jamb bolt M8 #{1}"), (r"MonitorHinge_(\d)", "Hinge 2020 #{1}"),
    (r"MonitorHingeLeaf_(\d)", "Hinge #{1} moving leaf"), (r"MonitorFrame_HingeStile", "Frame stile (hinge)"),
    (r"MonitorFrame_FarStile", "Frame far stile"), (r"MonitorFrame_ArmVesaTop", "VESA rail (upper holes)"),
    (r"MonitorFrame_ArmVesaBottom", "VESA rail (lower holes)"), (r"MonitorVesaScrew_(\d)", "VESA screw M4 #{1}"),
    (r"MonitorFrame_ArmBottom", "Frame bottom rail"), (r"MonitorFrame_Bracket_(\d)", "Frame corner bracket #{1}"),
    (r"Monitor_24", "Monitor 24\u2033"),
    (r"GalleyPost_Rear", "Galley post (rear, 2020)"), (r"GalleyPostBolt_Rear", "Galley post rear body bolt M8"),
    (r"GalleyPostFoot_Rear_(\d)", "Galley post rear floor bracket #{1}"),
    (r"MonitorLatchFolded", "Draw latch #1 (folded)"), (r"MonitorLatchFolded_Keeper", "Latch #1 keeper"),
    (r"MonitorStop", "Open stop"), (r"MonitorStopBracket", "Open stop bracket"),
    (r"MonitorMagnet_Open", "Magnet 20x6 (open)"), (r"MonitorMagnetStrike_Open", "Magnet steel strike"),
    (r"Kitchen_Fridge", "Fridge BougeRV CRX3 23 qt"), (r"Kitchen_FridgeSlide", "Fridge slide"),
    (r"Kitchen_DoorSink", "Door under sink"), (r"Kitchen_DoorUpper", "Upper cabinet door"),
    (r"Kitchen_UpperCabinet", "Upper cabinet"), (r"Kitchen_FlapBracket(\d)", "Folding bracket {1}"),
    (r"Kitchen_FlapBracketOpen(\d)", "Folding bracket {1} (open)"), (r"Kitchen_Flap", "Fold-out countertop"),
    (r"Kitchen_FlapOpen", "Fold-out countertop (open)"),
    # пропан, газ, датчики
    (r"Propane_Locker", "Propane locker"), (r"Propane_LockerDoor", "Propane locker door"),
    (r"Propane_Vent", "Locker vent tube 1″"), (r"Propane_Cylinder", "Propane cylinder 20 lb"),
    (r"Propane_Regulator", "Propane regulator"), (r"Propane_LockerLid", "Locker acrylic lid 1/8″"), (r"Gas_WallGrommet", "Gas hose wall grommet"), (r"Gas_Line", "Gas line"), (r"Gas_Bulkhead", "Gas bulkhead fitting"),
    (r"Safety_LPCO", "LP + CO detector"), (r"Safety_CO_Bed", "CO detector at bed"),
    # багажник
    (r"TrunkShelf", "Trunk"), (r"Trunk2_PlateP3m", "Post plate P3m"), (r"Trunk2_PostP3mBolt", "Bolt 3/8″ P3m"),
    (r"Trunk2_PostP3m", "Post P3m"), (r"Trunk2_SpinePlate_(\d)", "Spine post plate {1}"),
    (r"Trunk2_SpinePost_(\d)", "Spine post {1}"), (r"Trunk2_SlidePass", "Slide 44″ (passenger side)"),
    (r"Trunk2_SlideSpine", "Slide 44″ (spine side)"), (r"Trunk1_SlidePass", "Slide 36″ (passenger side)"),
    (r"Trunk1_SlideSpine", "Slide 36″ (spine side)"), (r"Trunk(\d)_P3Shim", "Slide shim 4 mm (level {1})"),
    (r"Trunk2_Shelf", "Upper trunk shelf"), (r"Trunk2_ShelfBolt_(\w+)", "Shelf cleat bolt {1}"),
    (r"Trunk2_ShelfCleat_(\w+)", "Shelf cleat {1}"), (r"Trunk2_TrayFwd", "Upper drawer (slides forward)"),
    (r"Trunk2_TrayFwd_Out", "Upper drawer (open)"), (r"Trunk1_Drawer", "Lower drawer (slides rearward)"),
    (r"Trunk1_Drawer_Out", "Lower drawer (open)"),
    # шкафчики, проёмы
    (r"WallCabinets", "Ceiling cabinets"), (r"CabPass_(\d)", "Cabinet passenger {1}"),
    (r"CabPass_(\d)_Door", "Cabinet passenger {1} door"), (r"CabDrv_(\d)", "Cabinet driver {1}"),
    (r"CabDrv_(\d)_Door", "Cabinet driver {1} door"),
    (r"Openings", "Door openings"), (r"Opening_SlidingDoor", "Sliding door opening"),
    (r"RoofRack", "Roof rack + solar"), (r"RoofPin_(pY|nY)_(\d)", "Roof pin {1} #{2}"),
    (r"RoofMount_(pY|nY)_(\d)", "Roof mount BSWAN {1} #{2}"), (r"RoofMountRubber_(pY|nY)_(\d)", "Roof mount rubber {1} #{2}"),
    (r"RoofRail_(pY|nY)_L(\d)([ab]?)", "Roof rail {1} L{2}{3}"), (r"RoofRail_(pY|nY)_([ab])", "Roof rail 2040 {1} {2}"),
    (r"RoofSplice_(pY|nY)_([oi])(\d)", "Rail splice {1} {2}{3}"), (r"RoofSplicePlate_(pY|nY)_(\d)", "Rail splice plate {1} #{2}"),
    (r"RoofMountBolt_(pY|nY)_(\d)([ab])", "Mount bolt {1} #{2}{3}"), (r"RoofSplice_(pY|nY)_L(\d)_([oi])", "Rail splice {1} L{2} {3}"),
    (r"RoofTiePlate_(pY|nY)_(\d+)", "Rail tie plate {1} #{2}"), (r"RoofCross_(\d)", "Roof crossbar #{1}"),
    (r"RoofCrossBracket_(\d)_(pY|nY)_([rf])", "Crossbar bracket #{1} {2} {3}"),
    (r"RoofCrossBracket_(\d)_(pY|nY)", "Crossbar bracket #{1} {2}"), (r"RoofCrossBolt_(\d)_(pY|nY)", "Crossbar end bolt #{1} {2}"),
    (r"RoofFlueBoard", "Flue board (plywood)"),
    (r"SolarPanel_R(\d)C(\d)", "Solar panel R{1}C{2}"), (r"SolarPanel_R(\d)C(\d)_Frame", "Solar panel R{1}C{2} frame"),
    (r"Opening_RearDoors", "Rear doors opening"), (r"RearDoorLeaf_Driver", "Rear door leaf (driver)"),
    (r"RearDoorLeaf_Passenger", "Rear door leaf (passenger)"),
]


def english_label(name):
    """Английская короткая подпись детали по её obj.Name."""
    for pat, fmt in EN_LABELS:
        m = re.fullmatch(pat, name)
        if m:
            gs = [(str(int(g)) if g.isdigit() else {"pY": "driver", "nY": "passenger"}.get(g, g)) for g in m.groups()]
            return fmt.format(None, *gs) if gs else fmt
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", name.replace("_", " ")).strip()


def short_labels(doc, max_len=45):
    """Label — короткое название по-английски (EN_LABELS), Label2 — полное описание по-русски (+ заметки Dimitri)."""
    used = {}
    for o in doc.Objects:
        full = _INTENDED.get(o.Name, o.Label)
        short = english_label(o.Name)
        base = short
        used[base] = used.get(base, 0) + 1
        if used[base] > 1:
            short = "%s #%d" % (base, used[base])
        note = USER_NOTES.get(o.Name)
        o.Label2 = (note + " | " if note else "") + full
        o.Label = short


# Каждая функция-раздел получает контекст сборки S (state.py). В начале она берёт из него то, что построили
# предыдущие разделы, в конце — кладёт то, что нужно следующим. Порядок разделов — в build.py.


def finalize(S):
    """Пересчёт, профили strut, короткие подписи, ссылки «где купить», скрытие слоёв, вид, сохранение .FCStd."""
    # ── из контекста сборки S: то, что построили предыдущие разделы ──
    doc = S.doc
    doc.recompute()
    apply_strut_profiles(doc)
    doc.recompute()
    short_labels(doc)
    apply_buy_urls(doc)
    hide_default(doc)
    try:                                                      # начальный вид — «приятный угол» Dimitri
        import FreeCADGui as Gui
        if Gui.activeDocument():
            Gui.activeDocument().activeView().setCamera(VIEW_CAMERA)
    except Exception:
        pass
    os.makedirs(os.path.dirname(SAVE_PATH), exist_ok=True)
    doc.saveAs(SAVE_PATH)
