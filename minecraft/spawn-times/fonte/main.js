// Spawn AF: times, timer de PvP, spawn indestrutivel e proibicao de repetidores.
import { world, system, GameMode, BlockTypes } from "@minecraft/server";

// ---------------- configuracao ----------------
const TIMER_SEGUNDOS = 3600;            // 1 hora sem PvP depois de apertar o botao
const REPARO_TICKS = 2400;              // reconstroi o spawn a cada 2 minutos (se alguem estiver perto)
const ITENS_PROIBIDOS = new Set(["minecraft:repeater"]);
const BLOCOS_PROIBIDOS = new Set(["minecraft:powered_repeater", "minecraft:unpowered_repeater"]);
const TIMES = {
  vermelho: { tag: "time_vermelho", cor: "§c", nome: "VERMELHO" },
  azul: { tag: "time_azul", cor: "§9", nome: "AZUL" },
};
// regiao protegida, relativa a origem do spawn
const REG = { x1: -23, y1: -4, z1: -23, x2: 23, y2: 30, z2: 25 };
const BOTAO = { x: 0, y: 5, z: 0 };
const SPAWN_REL = { x: 0, y: 4, z: 13 };

// ---------------- estado persistente ----------------
const P = (k, v) => (v === undefined ? world.getDynamicProperty(k) : world.setDynamicProperty(k, v));
const origem = () => { const s = P("af:origem"); return s ? JSON.parse(s) : undefined; };
const estado = () => P("af:estado") ?? "aguardando";       // aguardando | contando | pvp
const restante = () => P("af:restante") ?? TIMER_SEGUNDOS;

function naRegiao(loc, dimId) {
  const o = origem();
  if (!o || dimId !== "minecraft:overworld") return false;
  const x = Math.floor(loc.x) - o.x, y = Math.floor(loc.y) - o.y, z = Math.floor(loc.z) - o.z;
  return x >= REG.x1 && x <= REG.x2 && y >= REG.y1 && y <= REG.y2 && z >= REG.z1 && z <= REG.z2;
}
const absoluto = (o, r) => ({ x: o.x + r.x, y: o.y + r.y, z: o.z + r.z });
const criativo = (p) => p.getGameMode() === GameMode.Creative;
const fmt = (s) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
const overworld = () => world.getDimension("minecraft:overworld");
function avisarTodos(msg) { for (const p of world.getAllPlayers()) p.sendMessage(msg); }
function cmd(c) { try { overworld().runCommand(c); return true; } catch (e) { console.warn("[AF] comando falhou: " + c + " -> " + e); return false; } }

// ---------------- construcao do spawn (uma vez) ----------------
const esperaSpawn = new Map();
function tentarConstruir() {
  if (P("af:construido")) return;
  for (const p of world.getAllPlayers()) {
    if (p.dimension.id !== "minecraft:overworld" || !p.isOnGround) continue;
    const t = (esperaSpawn.get(p.id) ?? 0) + 1; esperaSpawn.set(p.id, t);
    if (t < 5) continue;                                   // espera ~5 s apos entrar
    const o = { x: Math.floor(p.location.x), y: Math.floor(p.location.y), z: Math.floor(p.location.z) };
    const abaixo = p.dimension.getBlock({ x: o.x, y: o.y - 1, z: o.z });
    if (!abaixo || abaixo.isAir || abaixo.isLiquid) continue;
    if (!cmd(`execute positioned ${o.x} ${o.y} ${o.z} run function af/construir`)) return;
    P("af:origem", JSON.stringify(o));
    P("af:construido", true);
    cmd(`structure save af_spawn ${o.x + REG.x1} ${o.y + REG.y1} ${o.z + REG.z1} ${o.x + REG.x2} ${o.y + REG.y2} ${o.z + REG.z2} false disk true`);
    const sp = absoluto(o, SPAWN_REL);
    world.setDefaultSpawnLocation(sp);
    world.gameRules.spawnRadius = 0;
    for (const q of world.getAllPlayers()) {
      if (q.dimension.id === "minecraft:overworld") q.teleport(sp, { facingLocation: absoluto(o, { x: 0, y: 4, z: 0 }) });
    }
    avisarTodos("§d✦ Spawn construído! §7Aperte o §ebotão§7 na fonte central para iniciar 1 hora sem PvP.");
    return;
  }
}
function reparar() {
  const o = origem(); if (!o) return;
  const perto = world.getAllPlayers().some((p) => p.dimension.id === "minecraft:overworld" &&
    Math.abs(p.location.x - o.x) < 96 && Math.abs(p.location.z - o.z) < 96);
  if (perto) cmd(`structure load af_spawn ${o.x + REG.x1} ${o.y + REG.y1} ${o.z + REG.z1}`);
}
let reparoAgendado = false;
function agendarReparo() {
  if (reparoAgendado) return; reparoAgendado = true;
  system.runTimeout(() => { reparoAgendado = false; reparar(); }, 40);
}

// ---------------- protecao do spawn ----------------
const COLOCADORES = ["bucket", "spawn_egg", "flint_and_steel", "fire_charge", "bone_meal", "armor_stand", "boat", "minecart",
  "end_crystal", "item_frame", "painting", "redstone", "seeds", "sign", "banner", "bed", "door", "torch", "string", "lead"];
function colocaAlgo(id) {
  try { if (BlockTypes.get(id)) return true; } catch {}
  return COLOCADORES.some((k) => id.includes(k));
}
world.beforeEvents.playerBreakBlock.subscribe((ev) => {
  if (naRegiao(ev.block.location, ev.block.dimension.id) && !criativo(ev.player)) ev.cancel = true;
});
const FACES = { Up: [0, 1, 0], Down: [0, -1, 0], North: [0, 0, -1], South: [0, 0, 1], East: [1, 0, 0], West: [-1, 0, 0] };
world.beforeEvents.playerInteractWithBlock.subscribe((ev) => {
  const { block, player, itemStack } = ev;
  if (itemStack && ITENS_PROIBIDOS.has(itemStack.typeId)) { ev.cancel = true; return; }
  if (BLOCOS_PROIBIDOS.has(block.typeId)) {
    ev.cancel = true;
    system.run(() => { try { block.setType("minecraft:air"); } catch {} });
    return;
  }
  if (criativo(player)) return;
  const f = FACES[ev.blockFace] ?? [0, 0, 0];
  const alvo = { x: block.location.x + f[0], y: block.location.y + f[1], z: block.location.z + f[2] };
  const dim = block.dimension.id;
  if (naRegiao(block.location, dim) || naRegiao(alvo, dim)) {
    if (block.typeId.endsWith("button")) return;   // o botao do timer pode ser usado
    if (itemStack && colocaAlgo(itemStack.typeId)) ev.cancel = true;
  }
});
world.afterEvents.playerPlaceBlock.subscribe((ev) => {
  const b = ev.block;
  if (BLOCOS_PROIBIDOS.has(b.typeId)) { b.setType("minecraft:air"); ev.player.onScreenDisplay.setActionBar("§cRepetidores são proibidos neste mundo."); return; }
  if (naRegiao(b.location, b.dimension.id) && !criativo(ev.player)) agendarReparo();
});
world.beforeEvents.explosion.subscribe((ev) => {
  const blocos = ev.getImpactedBlocks();
  const fora = blocos.filter((b) => !naRegiao(b.location, ev.dimension.id));
  if (fora.length !== blocos.length) ev.setImpactedBlocks(fora);
});
world.afterEvents.pistonActivate.subscribe((ev) => {
  const l = ev.block.location, o = origem();
  if (o && ev.dimension.id === "minecraft:overworld" && Math.abs(l.x - o.x) < 40 && Math.abs(l.z - o.z) < 40) agendarReparo();
});

// ---------------- times ----------------
function timeDe(p) { for (const [k, t] of Object.entries(TIMES)) if (p.hasTag(t.tag)) return k; return undefined; }
function contarTimes() {
  const n = { vermelho: 0, azul: 0 };
  for (const id of world.getDynamicPropertyIds()) if (id.startsWith("af:time:")) { const t = P(id); if (t in n) n[t]++; }
  return n;
}
function definirTime(p, t) {
  for (const x of Object.values(TIMES)) p.removeTag(x.tag);
  p.addTag(TIMES[t].tag);
  P("af:time:" + p.id, t);
  aplicarNome(p);
}
function aplicarNome(p) {
  const t = timeDe(p); if (!t) return;
  p.nameTag = `${TIMES[t].cor}[${TIMES[t].nome}] §f${p.name}`;
}
world.afterEvents.playerSpawn.subscribe(({ player, initialSpawn }) => {
  if (!timeDe(player)) {
    const n = contarTimes();
    const t = n.vermelho < n.azul ? "vermelho" : n.azul < n.vermelho ? "azul" : (Math.random() < 0.5 ? "vermelho" : "azul");
    definirTime(player, t);
    player.onScreenDisplay.setTitle(`${TIMES[t].cor}Time ${TIMES[t].nome}`, { subtitle: "§7Você não pode atacar seus aliados", fadeInDuration: 10, stayDuration: 60, fadeOutDuration: 20 });
    avisarTodos(`${TIMES[t].cor}${player.name} §7entrou no time ${TIMES[t].cor}${TIMES[t].nome}`);
  } else aplicarNome(player);
  if (initialSpawn) esperaSpawn.set(player.id, 0);
});

// sem fogo amigo + sem PvP enquanto o timer nao acabar
world.beforeEvents.entityHurt.subscribe((ev) => {
  const vitima = ev.hurtEntity;
  if (vitima.typeId !== "minecraft:player") return;
  const atacante = ev.damageSource.damagingEntity;
  if (!atacante || atacante.typeId !== "minecraft:player" || atacante.id === vitima.id) return;
  if (estado() !== "pvp") { ev.cancel = true; return; }
  const ta = timeDe(atacante);
  if (ta && ta === timeDe(vitima)) ev.cancel = true;
});

// ---------------- botao + timer ----------------
world.afterEvents.buttonPush.subscribe((ev) => {
  const o = origem(); if (!o) return;
  const b = ev.block.location, alvo = absoluto(o, BOTAO);
  if (b.x !== alvo.x || b.y !== alvo.y || b.z !== alvo.z) return;
  const quem = ev.source?.typeId === "minecraft:player" ? ev.source : undefined;
  const e = estado();
  if (e === "aguardando") {
    P("af:estado", "contando"); P("af:restante", TIMER_SEGUNDOS);
    world.gameRules.pvp = false;
    avisarTodos(`§a${quem ? quem.name : "Alguém"} iniciou o timer! §7O PvP será liberado em §e1 hora§7.`);
    for (const p of world.getAllPlayers()) p.playSound("random.levelup");
  } else if (e === "contando") {
    quem?.sendMessage(`§7O timer já está rodando: §e${fmt(restante())}§7 até o PvP.`);
  } else quem?.sendMessage("§cO PvP já está liberado!");
});

function liberarPvp() {
  P("af:estado", "pvp"); P("af:restante", 0);
  world.gameRules.pvp = true;
  for (const p of world.getAllPlayers()) {
    p.onScreenDisplay.setTitle("§4PvP LIBERADO!", { subtitle: "§7Cuidado com o time inimigo", fadeInDuration: 5, stayDuration: 70, fadeOutDuration: 20 });
    p.playSound("raid.horn");
  }
  removerBarras();
}

// barra de chefe (topo da tela) que mostra o tempo; uma entidade invisivel segue cada jogador
const barras = new Map();
function removerBarras() {
  for (const e of barras.values()) { try { if (e.isValid) e.remove(); } catch {} }
  barras.clear();
}
function atualizarBarras() {
  const s = restante();
  const nome = `§ePvP desativado §f${fmt(s)}`;
  const vida = Math.max(1, Math.ceil((s / TIMER_SEGUNDOS) * 100));
  for (const p of world.getAllPlayers()) {
    let e = barras.get(p.id);
    if (!e || !e.isValid || e.dimension.id !== p.dimension.id) {
      try { if (e?.isValid) e.remove(); } catch {}
      try { e = p.dimension.spawnEntity("af:timer", p.location); barras.set(p.id, e); } catch { continue; }
    }
    e.nameTag = nome;
    e.getComponent("minecraft:health")?.setCurrentValue(vida);
  }
  for (const [id, e] of barras) if (!world.getEntity(id)) { try { if (e.isValid) e.remove(); } catch {} barras.delete(id); }
}
function seguirJogadores() {
  for (const p of world.getAllPlayers()) {
    const e = barras.get(p.id);
    if (e?.isValid && e.dimension.id === p.dimension.id) {
      const l = p.location;
      try { e.teleport({ x: l.x, y: l.y - 1.5, z: l.z }); } catch {}
    }
  }
}
// remove barras "orfas" que ficaram salvas no mundo
world.afterEvents.entityLoad.subscribe(({ entity }) => {
  if (entity.typeId === "af:timer" && ![...barras.values()].some((e) => e.id === entity.id)) entity.remove();
});

// ---------------- proibicao de repetidores ----------------
function varrerInventarios() {
  for (const p of world.getAllPlayers()) {
    let removido = false;
    const inv = p.getComponent("minecraft:inventory")?.container;
    if (inv) for (let i = 0; i < inv.size; i++) {
      const it = inv.getItem(i);
      if (it && ITENS_PROIBIDOS.has(it.typeId)) { inv.setItem(i, undefined); removido = true; }
    }
    const cursor = p.getComponent("minecraft:cursor_inventory");
    if (cursor?.item && ITENS_PROIBIDOS.has(cursor.item.typeId)) { cursor.clear(); removido = true; }
    if (removido) p.onScreenDisplay.setActionBar("§cRepetidores são proibidos neste mundo.");
  }
}

// ---------------- comandos de admin (/scriptevent, precisa de operador) ----------------
system.afterEvents.scriptEventReceive.subscribe((ev) => {
  const src = ev.sourceEntity;
  if (ev.id === "af:time") {               // /scriptevent af:time <jogador> <vermelho|azul>
    const [nome, t] = ev.message.trim().split(/\s+/);
    const p = world.getAllPlayers().find((x) => x.name.toLowerCase() === (nome ?? "").toLowerCase());
    if (p && TIMES[t]) { definirTime(p, t); avisarTodos(`${TIMES[t].cor}${p.name} §7agora é do time ${TIMES[t].cor}${TIMES[t].nome}`); }
    else src?.sendMessage?.("§cUso: /scriptevent af:time <jogador> <vermelho|azul>");
  } else if (ev.id === "af:resetar_timer") { // volta para o estado inicial (PvP desligado, botao ativo)
    P("af:estado", "aguardando"); P("af:restante", TIMER_SEGUNDOS); world.gameRules.pvp = false; removerBarras();
    avisarTodos("§7O timer de PvP foi resetado. Aperte o botão no spawn para começar.");
  } else if (ev.id === "af:reparar") reparar();
});

// ---------------- loops ----------------
world.afterEvents.worldLoad.subscribe(() => {
  for (const id of ["minecraft:overworld", "minecraft:nether", "minecraft:the_end"]) {
    try { for (const e of world.getDimension(id).getEntities({ type: "af:timer" })) e.remove(); } catch {}
  }
  if (estado() !== "pvp") world.gameRules.pvp = false;
});

let tick = 0;
system.runInterval(() => {
  tick++;
  if (estado() === "contando") seguirJogadores();
  if (tick % 10 === 0) varrerInventarios();
  if (tick % 20 === 0) {
    tentarConstruir();
    const e = estado();
    if (e !== "pvp" && world.gameRules.pvp) world.gameRules.pvp = false;
    if (e === "contando") {
      const s = restante() - 1;
      if (s <= 0) liberarPvp();
      else {
        P("af:restante", s);
        atualizarBarras();
        if (s <= 10) for (const p of world.getAllPlayers()) { p.onScreenDisplay.setTitle(`§c${s}`); p.playSound("note.pling"); }
      }
    } else if (e === "aguardando") {
      const o = origem();
      if (o) for (const p of world.getAllPlayers()) {
        if (naRegiao(p.location, p.dimension.id)) p.onScreenDisplay.setActionBar("§7PvP desligado • aperte o §ebotão§7 na fonte para iniciar §e1h§7 de proteção");
      }
    }
  }
  if (tick % REPARO_TICKS === 0 && P("af:construido")) reparar();
}, 1);
