import os, sys, json, uuid, struct, zipfile, shutil, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import build
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(OUT, "world"); shutil.rmtree(W, ignore_errors=True)
V = build()
# ---- comandos: preparo do terreno + blocos (agrupados em fills ao longo de x)
cmds = []
A = 23
for y0 in range(0, 42, 14):
    cmds.append(f"fill ~-{A} ~{y0} ~-{A} ~{A} ~{y0+13} ~{A+2} air")
for rep in ("air", "water", "lava", "flowing_water"):
    cmds.append(f"fill ~-{A} ~-8 ~-{A} ~{A} ~-2 ~{A+2} dirt replace {rep}")
cmds.append(f"fill ~-{A} ~-1 ~-{A} ~{A} ~-1 ~{A+2} grass_block")
late_keys = ("button", "amethyst_cluster", "soul_lantern", "water", "sign")
rows = {}
for (x, y, z), b in V.items(): rows.setdefault((y, z), {})[x] = b
late = []
for (y, z) in sorted(rows):
    row = rows[(y, z)]; xs = sorted(row); i = 0
    while i < len(xs):
        x0 = xs[i]; b = row[x0]; j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1 and row[xs[j + 1]] == b: j += 1
        x1 = xs[j]
        c = f"setblock ~{x0} ~{y} ~{z} {b}" if x0 == x1 else f"fill ~{x0} ~{y} ~{z} ~{x1} ~{y} ~{z} {b}"
        (late if any(k in b for k in late_keys) else cmds).append(c)
        i = j + 1
cmds += late
print(len(cmds), "comandos")
# ---- behavior pack
bp = os.path.join(W, "behavior_packs", "af_spawn"); rp = os.path.join(W, "resource_packs", "af_spawn_rp")
for p in ("functions/af", "scripts", "entities", "recipes"): os.makedirs(os.path.join(bp, p), exist_ok=True)
for p in ("entity", "models/entity"): os.makedirs(os.path.join(rp, p), exist_ok=True)
U = uuid.uuid5
NS = uuid.UUID("6f1c3a52-6d2b-4c47-9a39-2f9e2b8f0a11")
bp_id, rp_id = str(U(NS, "bp")), str(U(NS, "rp"))
VER = [1, 1, 0]
def dump(path, obj): open(path, "w").write(json.dumps(obj, indent=2, ensure_ascii=False))
dump(os.path.join(bp, "manifest.json"), {"format_version": 2,
  "header": {"name": "Spawn AF (times + timer PvP)", "description": "Spawn indestrutivel, 2 times, timer de PvP e repetidores proibidos", "uuid": bp_id, "version": VER, "min_engine_version": [1, 21, 80]},
  "modules": [{"type": "data", "uuid": str(U(NS, "bp-data")), "version": VER},
              {"type": "script", "language": "javascript", "uuid": str(U(NS, "bp-script")), "version": VER, "entry": "scripts/main.js"}],
  "dependencies": [{"module_name": "@minecraft/server", "version": "2.6.0"}, {"uuid": rp_id, "version": VER}]})
open(os.path.join(bp, "functions/af/construir.mcfunction"), "w").write("\n".join(cmds) + "\n")
shutil.copy(os.path.join(HERE, "main.js"), os.path.join(bp, "scripts/main.js"))
dump(os.path.join(bp, "entities/timer.json"), {"format_version": "1.20.0", "minecraft:entity": {
  "description": {"identifier": "af:timer", "is_spawnable": False, "is_summonable": True, "is_experimental": False},
  "components": {"minecraft:boss": {"hud_range": 4, "should_darken_sky": False},
    "minecraft:health": {"value": 100, "max": 100},
    "minecraft:damage_sensor": {"triggers": {"cause": "all", "deals_damage": False}},
    "minecraft:collision_box": {"width": 0.01, "height": 0.01},
    "minecraft:physics": {"has_gravity": False, "has_collision": False},
    "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False},
    "minecraft:breathable": {"breathes_air": True, "breathes_water": True, "breathes_lava": True, "breathes_solids": True},
    "minecraft:fire_immune": {}, "minecraft:knockback_resistance": {"value": 1},
    "minecraft:nameable": {"always_show": False, "allow_name_tag_renaming": False},
    "minecraft:type_family": {"family": ["af_timer", "inanimate"]}}}})
# receita do repetidor substituida por uma impossivel (barreira nao existe no sobrevivencia)
dump(os.path.join(bp, "recipes/repeater.json"), {"format_version": "1.20.10", "minecraft:recipe_shaped": {
  "description": {"identifier": "minecraft:repeater"}, "tags": ["crafting_table"],
  "pattern": ["B"], "key": {"B": {"item": "minecraft:barrier"}}, "result": {"item": "minecraft:repeater"}}})
# ---- resource pack (entidade invisivel da barra)
dump(os.path.join(rp, "manifest.json"), {"format_version": 2,
  "header": {"name": "Spawn AF (recursos)", "description": "Barra do timer de PvP", "uuid": rp_id, "version": VER, "min_engine_version": [1, 21, 80]},
  "modules": [{"type": "resources", "uuid": str(U(NS, "rp-res")), "version": VER}]})
dump(os.path.join(rp, "entity/timer.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": {
  "identifier": "af:timer", "materials": {"default": "entity_alphatest"}, "textures": {"default": "textures/entity/steve"},
  "geometry": {"default": "geometry.af_vazio"}, "render_controllers": ["controller.render.default"]}}})
dump(os.path.join(rp, "models/entity/af_vazio.geo.json"), {"format_version": "1.12.0", "minecraft:geometry": [{
  "description": {"identifier": "geometry.af_vazio", "texture_width": 16, "texture_height": 16}, "bones": [{"name": "root", "pivot": [0, 0, 0]}]}]})
dump(os.path.join(W, "world_behavior_packs.json"), [{"pack_id": bp_id, "version": VER}])
dump(os.path.join(W, "world_resource_packs.json"), [{"pack_id": rp_id, "version": VER}])
open(os.path.join(W, "levelname.txt"), "w").write("Spawn AF - Times")
# ---- level.dat (NBT little-endian)
def s(t): b = t.encode(); return struct.pack("<H", len(b)) + b
def tag(tid, n, p): return bytes([tid]) + s(n) + p
B = lambda n, v: tag(1, n, struct.pack("<b", v)); I = lambda n, v: tag(3, n, struct.pack("<i", v))
L = lambda n, v: tag(4, n, struct.pack("<q", v)); S = lambda n, v: tag(8, n, s(v))
def C(n, it): return tag(10, n, b"".join(it) + b"\x00")
def Li(n, vals): return tag(9, n, bytes([3]) + struct.pack("<i", len(vals)) + b"".join(struct.pack("<i", v) for v in vals))
SEED = -650865072457599494
body = C("", [S("LevelName", "Spawn AF - Times"), L("RandomSeed", SEED), I("GameType", 0), I("Difficulty", 2),
  I("Generator", 1), I("StorageVersion", 10), I("NetworkVersion", 685), I("Platform", 2),
  I("SpawnX", 0), I("SpawnY", 32767), I("SpawnZ", 0), B("commandsEnabled", 0), B("hasBeenLoadedInCreative", 0),
  B("bonusChestEnabled", 0), B("spawnMobs", 1), B("dodaylightcycle", 1), B("keepinventory", 0),
  B("showcoordinates", 1), B("pvp", 0), B("naturalregeneration", 1), B("mobgriefing", 1), B("dofiretick", 1),
  B("MultiplayerGame", 1), B("LANBroadcast", 1), I("XBLBroadcastIntent", 3), I("PlatformBroadcastIntent", 3),
  B("texturePacksRequired", 1), I("serverChunkTickRange", 4), I("spawnradius", 0), L("Time", 0),
  I("functioncommandlimit", 20000), I("maxcommandchainlength", 65535),
  Li("lastOpenedWithVersion", [1, 21, 80, 0, 0]), Li("MinimumCompatibleClientVersion", [1, 21, 80, 0, 0]),
  C("experiments", [B("experiments_ever_used", 0), B("saved_with_toggled_experiments", 0)])])
open(os.path.join(W, "level.dat"), "wb").write(struct.pack("<ii", 10, len(body)) + body)
mw = os.path.join(OUT, "Spawn_AF_Times.mcworld")
if os.path.exists(mw): os.remove(mw)
with zipfile.ZipFile(mw, "w", zipfile.ZIP_DEFLATED) as zf:
    for root, _, files in os.walk(W):
        for f in files: p = os.path.join(root, f); zf.write(p, os.path.relpath(p, W))
print(mw, os.path.getsize(mw))
