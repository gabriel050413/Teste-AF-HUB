"""Gera os voxels do spawn (inspirado no video 'Minecraft Server Spawn Build Tutorial').
Coordenadas relativas a origem: (0,0,0) = posicao dos pes do jogador no chao original.
A superficie do gramado fica em y=-1, o topo da plataforma em y=3."""
import math
def d(x, z): return math.hypot(x, z)
STAIR = 'deepslate_brick_stairs ["weirdo_direction"={w},"upside_down_bit"={u}]'
def stair(w, up=False, mat="deepslate_brick_stairs"):
    return f'{mat} ["weirdo_direction"={w},"upside_down_bit"={"true" if up else "false"}]'
# weirdo_direction: 0=leste(+x) 1=oeste(-x) 2=sul(+z) 3=norte(-z)
def outward(dx, dz):
    if abs(dx) >= abs(dz): return 1 if dx > 0 else 0   # parte alta virada pra dentro
    return 3 if dz > 0 else 2

# (x, z, kit) - lado esquerdo: time Renzo & Isaak, lado direito: time Gabriel & Heitor
KITS = [(-11, 9, "bipe"), (-8, 8, "isaak"), (-5, 9, "renzo"), (5, 9, "gabriel"), (8, 8, "heitor")]
SIGN_Y = 4

def build():
    V = {}
    def put(x, y, z, b): V[(x, y, z)] = b
    R = 17.4
    rng = range(-19, 20)
    # ---------- plataforma (y=0..3)
    for x in rng:
        for z in rng:
            dd = d(x, z)
            if dd <= R + 1.0 and dd > R:
                put(x, 0, z, "polished_deepslate_slab")         # rodape
            if dd <= R:
                edge = dd > R - 1.0
                for y in range(0, 3):
                    if edge:
                        put(x, y, z, "cracked_deepslate_bricks" if (x * 7 + z * 13 + y * 5) % 9 == 0 else "deepslate_bricks")
                    else:
                        put(x, y, z, "deepslate")
                # topo
                if dd > R - 1.0: top = "polished_deepslate"
                elif dd > R - 2.6: top = "deepslate_tiles"
                elif dd > 4.5:
                    spoke = abs(x) <= 1 or abs(z) <= 1 or abs(abs(x) - abs(z)) == 0
                    top = "deepslate_tiles" if spoke else "white_concrete"
                    if dd > R - 3.6 and not spoke: top = "white_concrete"
                else:
                    top = "deepslate_bricks"
                put(x, 3, z, top)
            # faixa de deepslate entre o branco e a borda (anel)
            if R - 3.6 < dd <= R - 2.6: put(x, 3, z, "deepslate_bricks")
    # ---------- fonte central
    for x in range(-5, 6):
        for z in range(-5, 6):
            dd = d(x, z)
            if dd <= 3.5:
                put(x, 2, z, "sea_lantern")
                put(x, 3, z, "water")
            elif dd <= 4.5:
                put(x, 3, z, "polished_deepslate")
                put(x, 4, z, "deepslate_tile_slab")
    # pedestal com o botao
    put(0, 2, 0, "deepslate"); put(0, 3, 0, "chiseled_deepslate"); put(0, 4, 0, "chiseled_deepslate")
    put(0, 5, 0, 'polished_blackstone_button ["facing_direction"=1]')
    # ---------- totem flutuante de ametista sobre a fonte
    for (x, z) in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
        put(x, 12, z, "calcite")
    put(0, 13, 0, "calcite")
    for (x, z) in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        put(x, 13, z, 'amethyst_cluster ["minecraft:block_face"="up"]')
    for y in (14, 15, 16): put(0, y, 0, "amethyst_block")
    for (x, z) in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        put(x, 17, z, "calcite")
        put(x, 16, z, 'amethyst_cluster ["minecraft:block_face"="down"]')
    put(0, 17, 0, "calcite"); put(0, 18, 0, "calcite"); put(0, 19, 0, "amethyst_block")
    put(0, 20, 0, 'amethyst_cluster ["minecraft:block_face"="up"]')
    # ---------- torres (8, deixando a frente +z aberta)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        px, pz = round(12 * math.cos(a)), round(12 * math.sin(a))
        if pz >= 10 and abs(px) <= 6:   # nao bloquear a entrada
            continue
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                put(px + dx, 4, pz + dz, "polished_deepslate")
        for y in range(4, 12): put(px, y, pz, "amethyst_block")
        for dx, dz in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            for y in range(5, 11): put(px + dx, y, pz + dz, "deepslate_tile_wall")
        for dx, dz in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            put(px + dx, 5, pz + dz, stair(outward(dx, dz), False))
        # copa em forma de taca
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if (dx, dz) != (0, 0): put(px + dx, 11, pz + dz, "deepslate_tiles")
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if max(abs(dx), abs(dz)) == 2:
                    if abs(dx) == 2 and abs(dz) == 2:
                        put(px + dx, 12, pz + dz, "deepslate_bricks"); put(px + dx, 13, pz + dz, "deepslate_tile_wall")
                    else:
                        put(px + dx, 12, pz + dz, stair(outward(dx, dz), True))
                        put(px + dx, 13, pz + dz, "deepslate_brick_slab")
                elif (dx, dz) != (0, 0):
                    put(px + dx, 12, pz + dz, "deepslate_bricks")
        put(px, 12, pz, "amethyst_block")
        put(px, 13, pz, 'soul_lantern')
        put(px, 14, pz, "air")
    # ---------- escada de entrada (frente +z), quartzo branco
    for x in range(-2, 3):
        for (z, y) in [(18, 2), (19, 1), (20, 0)]:
            put(x, y, z, stair(3, False, "quartz_stairs"))
            for yy in range(-1, y): put(x, yy, z, "deepslate")
        put(x, 3, 17, "smooth_quartz")
        put(x, 3, 16, "smooth_quartz")
    for x in (-3, 3):
        for (z, y) in [(17, 3), (18, 3), (19, 2), (20, 1)]:
            for yy in range(0, y + 1): put(x, yy, z, "deepslate_bricks")
        put(x, 4, 17, "deepslate_tile_wall"); put(x, 5, 17, "soul_lantern")
        put(x, 0, 21, 'amethyst_cluster ["minecraft:block_face"="up"]')
        put(x, 2, 20, 'amethyst_cluster ["minecraft:block_face"="up"]')
    # ---------- botoes de personagem (kits) com placas
    for (x, z, kit) in KITS:
        mat = "crimson" if x < 0 else "warped"
        put(x, 3, z, "chiseled_deepslate"); put(x, 4, z, "chiseled_deepslate")
        put(x, 5, z, 'polished_blackstone_button ["facing_direction"=1]')
        put(x, 4, z + 1, f'{mat}_wall_sign ["facing_direction"=3]')
    return V

BUTTON = (0, 5, 0)
