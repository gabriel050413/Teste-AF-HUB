import math, struct, json, os, uuid, zipfile, shutil, sys
OUT = sys.argv[1]
W = os.path.join(OUT, "world")
shutil.rmtree(W, ignore_errors=True)
V = {}
def put(x,y,z,b): V[(x,y,z)] = b
def d(x,z): return math.hypot(x,z)
R = range(-14,15)
# ---- platform
for x in R:
    for z in R:
        dd = d(x,z)
        if dd <= 9.4:
            put(x,0,z, "smooth_quartz_slab" if dd > 8.4 else "polished_diorite")
        if dd <= 8.4:
            if dd > 7.4: put(x,1,z,"quartz_block")
            else:
                ring = int(dd) % 3
                put(x,1,z, ["smooth_quartz","calcite","polished_diorite"][ring] if dd>1.5 else "chiseled_quartz_block")
# front steps (+z)
for x in range(-2,3):
    put(x,1,8,'quartz_stairs ["weirdo_direction"=3,"upside_down_bit"=false]')
    put(x,1,9,"air")
    put(x,0,9,'quartz_stairs ["weirdo_direction"=3,"upside_down_bit"=false]')
    put(x,0,8,"quartz_block")
# path out front
for z in range(10,15):
    for x in range(-2,3):
        put(x,-1,z,"smooth_quartz" if abs(x)==2 else "moss_block")
for x in (-3,3):
    put(x,0,9,"quartz_block"); put(x,1,9,"lantern"); put(x,1,8,"quartz_block"); put(x,2,8,"lantern")
# ponds front corners
for sx in (-1,1):
    pond=[(sx*x,z) for x in range(4,9) for z in range(8,12) if d(sx*x,z)>9.6]
    ps=set(pond)
    for (x,z) in pond:
        put(x,-1,z,"water"); put(x,-2,z,"water"); put(x,-3,z,"stone_bricks")
    for (x,z) in pond:
        for ax in (-1,0,1):
            for az in (-1,0,1):
                n=(x+ax,z+az)
                if n not in ps and d(*n)>9.4 and (n[0],0,n[1]) not in V:
                    put(n[0],-1,n[1],"stone_bricks"); put(n[0],0,n[1],"smooth_quartz_slab")
    put(pond[3][0],0,pond[3][1],"waterlily"); put(pond[-3][0],0,pond[-3][1],"waterlily")
# ---- pillars
ang=[math.radians(22.5+45*k) for k in range(8)]
P1=[(round(6*math.cos(a)),round(6*math.sin(a))) for a in ang]
for (x,z) in P1:
    put(x,2,z,"chiseled_quartz_block")
    for y in range(3,10): put(x,y,z,"quartz_pillar")
    put(x,10,z,"chiseled_quartz_block")
    put(x,3,z+(0)," ") if False else None
    # ivy/azalea at pillar foot outside
    ox,oz=round(7.4*x/6.3),round(7.4*z/6.3)
    if (ox,1,oz) in V and oz<8: put(ox,2,oz,"azalea_leaves_flowered")
# entablature
for x in R:
    for z in R:
        dd=d(x,z)
        if 5.0<dd<=7.0: put(x,10,z,"smooth_quartz")
        if 5.0<dd<=7.9: put(x,11,z,"quartz_block" if dd<=7.0 else "smooth_quartz_slab")
        if 5.4<dd<=6.4: put(x,12,z,"smooth_quartz_slab")
        if 6.4<dd<=7.3 and (x+z)%2==0: put(x,12,z,"azalea_leaves_flowered")
# hanging lanterns under entablature between pillars
for k in range(8):
    a=math.radians(45*k+0.0)
    put(round(5.6*math.cos(a)),9,round(5.6*math.sin(a)),'lantern ["hanging"=true]')
# upper colonnade
P2=[(round(5*math.cos(a)),round(5*math.sin(a))) for a in ang]
for (x,z) in P2:
    for y in range(12,16): put(x,y,z,"quartz_pillar")
# upper ring + ceiling
for x in R:
    for z in R:
        dd=d(x,z)
        if dd<=6.4: put(x,16,z,"quartz_block" if dd>4.4 else ("lime_stained_glass" if dd<=1.5 else "smooth_quartz"))
        if 6.4<dd<=7.4: put(x,16,z,"azalea_leaves_flowered" if (x*3+z)%3 else "azalea_leaves")
        if 5.4<dd<=6.4 and (x+z)%3==0: put(x,15,z,"azalea_leaves_flowered")
put(0,15,0,'lantern ["hanging"=true]')
# dome
Rd=6.6
for x in R:
    for z in R:
        for y in range(17,24):
            r=math.sqrt(x*x+z*z+(y-16)**2)
            if Rd-1.3<r<=Rd:
                rib = x==0 or z==0 or abs(x)==abs(z)
                if y<=18 and not rib: b="lime_stained_glass"
                else: b="quartz_block" if rib else "smooth_quartz"
                put(x,y,z,b)
top=max(y for (x,y,z) in V if x==0 and z==0)
put(0,top+1,0,"quartz_pillar"); put(0,top+2,0,"chiseled_quartz_block"); put(0,top+3,0,'end_rod ["facing_direction"=1]')
# interior: benches + chest + crafting table
for (x,z,f) in [(-3,-3,0),(3,-3,1)]:
    pass
put(-4,2,0,'quartz_stairs ["weirdo_direction"=1,"upside_down_bit"=false]')
put(-4,2,1,'quartz_stairs ["weirdo_direction"=1,"upside_down_bit"=false]')
put(4,2,0,'quartz_stairs ["weirdo_direction"=0,"upside_down_bit"=false]')
put(4,2,1,'quartz_stairs ["weirdo_direction"=0,"upside_down_bit"=false]')
put(-1,2,-4,"crafting_table"); put(1,2,-4,'chest ["minecraft:cardinal_direction"="south"]')
put(0,2,-4,"barrel ")  if False else None
# flower ring around platform
for x in R:
    for z in R:
        dd=d(x,z)
        if 9.4<dd<=10.6 and (x,0,z) not in V and (x,-1,z) not in V:
            put(x,0,z, ["azalea_leaves_flowered","flowering_azalea","pink_petals","azalea"][ (x*7+z*3)%4 ])
# ---- commands
cmds=[]
cmds.append("fill ~-15 ~ ~-15 ~15 ~25 ~15 air")
cmds.append("fill ~-15 ~26 ~-15 ~15 ~45 ~15 air")
cmds.append("fill ~-15 ~-8 ~-15 ~15 ~-2 ~15 dirt replace air")
cmds.append("fill ~-15 ~-8 ~-15 ~15 ~-2 ~15 dirt replace water")
cmds.append("fill ~-15 ~-1 ~-15 ~15 ~-1 ~15 grass_block")
def key(k): x,y,z=k; return (y, x, z)
for k in sorted(V, key=key):
    b=V[k].strip()
    if b in ("air",): 
        cmds.append(f"setblock ~{k[0]} ~{k[1]} ~{k[2]} air"); continue
    cmds.append(f"setblock ~{k[0]} ~{k[1]} ~{k[2]} {b}")
# re-place hanging/attached things last
late=[c for c in cmds if "lantern" in c or "waterlily" in c or "end_rod" in c or "azalea\"" in c or "pink_petals" in c or "flowering_azalea" in c]
cmds=[c for c in cmds if c not in late]+late
items=[("bread",16),("stone_pickaxe",1),("stone_axe",1),("stone_sword",1),("torch",32),("oak_log",16),("cherry_sapling",4)]
for i,(it,n) in enumerate(items):
    cmds.append(f"replaceitem block ~1 ~2 ~-4 slot.container {i} {it} {n}")
cmds.append("setworldspawn ~ ~2 ~3")
cmds.append("gamerule spawnradius 0")
cmds.append("tp @a ~ ~2 ~3 facing ~ ~2 ~10")
cmds.append("scoreboard players set gz_done gz 1")
cmds.append('tellraw @a {"rawtext":[{"text":"§d✿ Bem-vindo ao Gazebo do Spawn! §7Baú com itens iniciais lá dentro."}]}')
print(len(cmds),"commands")
# ---- behavior pack
bp=os.path.join(W,"behavior_packs","gazebo_spawn")
os.makedirs(os.path.join(bp,"functions","gazebo"))
hid,mid=str(uuid.uuid4()),str(uuid.uuid4())
json.dump({"format_version":2,"header":{"name":"Gazebo Spawn","description":"Constroi o gazebo de quartzo no spawn","uuid":hid,"version":[1,0,0],"min_engine_version":[1,21,0]},
  "modules":[{"type":"data","uuid":mid,"version":[1,0,0]}]},open(os.path.join(bp,"manifest.json"),"w"),indent=2)
open(os.path.join(bp,"functions","gazebo","build.mcfunction"),"w").write("\n".join(cmds)+"\n")
open(os.path.join(bp,"functions","gazebo","tick.mcfunction"),"w").write("\n".join([
 "scoreboard objectives add gz dummy",
 "execute unless score gz_done gz matches 1 if entity @p run scoreboard players add gz_wait gz 1",
 "execute unless score gz_done gz matches 1 if score gz_wait gz matches 100.. as @p at @s unless block ~ ~-1 ~ air align xyz run function gazebo/build",
])+"\n")
json.dump({"values":["gazebo/tick"]},open(os.path.join(bp,"functions","tick.json"),"w"))
json.dump([{"pack_id":hid,"version":[1,0,0]}],open(os.path.join(W,"world_behavior_packs.json"),"w"))
open(os.path.join(W,"levelname.txt"),"w").write("Gazebo do Spawn")
# ---- level.dat (little-endian NBT)
def s(t): b=t.encode(); return struct.pack("<H",len(b))+b
def tag(tid,name,payload): return bytes([tid])+s(name)+payload
B=lambda n,v: tag(1,n,struct.pack("<b",v))
I=lambda n,v: tag(3,n,struct.pack("<i",v))
L=lambda n,v: tag(4,n,struct.pack("<q",v))
F=lambda n,v: tag(5,n,struct.pack("<f",v))
S=lambda n,v: tag(8,n,s(v))
def C(n,items): return tag(10,n,b"".join(items)+b"\x00")
def Lint(n,vals): return tag(9,n,bytes([3])+struct.pack("<i",len(vals))+b"".join(struct.pack("<i",v) for v in vals))
SEED=-650865072457599494
body=C("",[
 S("LevelName","Gazebo do Spawn"), L("RandomSeed",SEED), I("GameType",0), I("Difficulty",2),
 I("Generator",1), I("StorageVersion",10), I("NetworkVersion",685), I("Platform",2),
 I("SpawnX",0), I("SpawnY",32767), I("SpawnZ",0), B("commandsEnabled",0), B("hasBeenLoadedInCreative",0),
 B("cheatsEnabled",0) if False else B("bonusChestEnabled",0), B("spawnMobs",1), B("dodaylightcycle",1),
 B("keepinventory",0), B("doimmediaterespawn",0), B("showcoordinates",1), B("doinsomnia",1),
 B("pvp",1), B("naturalregeneration",1), B("mobgriefing",1), B("dofiretick",1),
 B("Hardcore",0), B("MultiplayerGame",1), B("LANBroadcast",1), B("XBLBroadcastIntent",3) if False else I("XBLBroadcastIntent",3),
 I("serverChunkTickRange",4), I("spawnradius",5), L("Time",0), L("LastPlayed",1765370000),
 I("functioncommandlimit",50000), I("maxcommandchainlength",65535),
 Lint("lastOpenedWithVersion",[1,21,130,0,0]), Lint("MinimumCompatibleClientVersion",[1,21,0,0,0]),
 B("isHardcore",0), B("experiments_ever_used",0) if False else C("experiments",[B("experiments_ever_used",0),B("saved_with_toggled_experiments",0)]),
])
open(os.path.join(W,"level.dat"),"wb").write(struct.pack("<ii",10,len(body))+body)
# ---- zip
mw=os.path.join(OUT,"Gazebo_do_Spawn.mcworld")
if os.path.exists(mw): os.remove(mw)
with zipfile.ZipFile(mw,"w",zipfile.ZIP_DEFLATED) as zf:
    for root,_,files in os.walk(W):
        for f in files:
            p=os.path.join(root,f); zf.write(p,os.path.relpath(p,W))
print(mw, os.path.getsize(mw))
