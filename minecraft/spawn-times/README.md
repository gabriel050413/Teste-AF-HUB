# Mundo Bedrock: Spawn AF (times + timer de PvP)

**Arquivo:** `Spawn_AF_Times.mcworld`. Abra no Minecraft Bedrock (1.21.80 ou mais novo). O mundo começa no modo Sobrevivência.
**Seed:** `-650865072457599494`

## O que tem
- **Spawn do vídeo:** a construção de deepslate e ametista do vídeo "Minecraft Server Spawn Build Tutorial". É construída sozinha uns 5 segundos depois do primeiro jogador entrar.
- **Spawn indestrutível:**
  - Ninguém quebra nem coloca blocos na área (exceto no criativo).
  - Explosões não afetam o spawn.
  - A cada 2 minutos, ou logo depois de um pistão ser ativado por perto, o spawn é restaurado automaticamente.
- **2 times:** **Renzo & Isaak** contra **Gabriel & Heitor**. Não dá para causar dano em quem é do seu time.
- **Botões de personagem:** ficam perto da entrada, cada um com uma placa com o nome. Apertar o seu botão coloca você no time certo e entrega o seu kit. Cada kit só pode ser pego uma vez, e cada jogador só pega um.

| Personagem | Time | Kit |
|---|---|---|
| Bipe | Renzo & Isaak | Sem item inicial |
| Isaak | Renzo & Isaak | Elytra (Inquebrável III, Remendo), 64 foguetes, capacete de diamante (Proteção IV, Inquebrável III, Remendo, Respiração III, Afinidade Aquática) |
| Renzo | Renzo & Isaak | Peitoral de netherite (Proteção IV, Inquebrável III, Remendo, Espinhos III), escudo (Inquebrável III, Remendo), espada de netherite (Afiação V, Aspecto Flamejante II, Pilhagem III, Repulsão II, Inquebrável III, Remendo) |
| Gabriel | Gabriel & Heitor | Picareta de netherite (Eficiência V, Fortuna III, Inquebrável III, Remendo), botas de netherite (Proteção IV, Peso Pena IV, Passos Profundos III, Velocidade das Almas III, Espinhos III, Inquebrável III, Remendo), espada de netherite (igual à do Renzo) |
| Heitor | Gabriel & Heitor | Tridente (Empalamento V, Lealdade III, Canalização, Inquebrável III, Remendo), calça de netherite (Proteção IV, Furtividade Ágil III, Espinhos III, Inquebrável III, Remendo) |
- **Botão do timer:** fica no pilar no meio da fonte. O PvP começa desligado. Quando alguém aperta o botão:
  - começa uma contagem de 1 hora, com uma barra no topo da tela;
  - ninguém é teletransportado, cada um continua onde está;
  - quando a contagem acaba, o PvP é liberado.
- **Repetidores proibidos:**
  - a receita foi desativada;
  - o item some do inventário;
  - qualquer repetidor colocado no mundo vira ar.

## Comandos de admin (precisam de cheats/operador)
- `/scriptevent af:time <jogador> <ri|gh>`: troca o time de um jogador (ri = Renzo & Isaak, gh = Gabriel & Heitor).
- `/scriptevent af:resetar_kit <bipe|isaak|renzo|gabriel|heitor|todos>`: libera um kit para ser pego de novo.
- `/scriptevent af:resetar_timer`: desliga o PvP e reativa o botão.
- `/scriptevent af:reparar`: restaura o spawn na hora.

## Gerar de novo
`python3 fonte/make.py <pasta_saida>`
