# Mundo Bedrock: Spawn AF (times + timer de PvP)

**Arquivo:** `Spawn_AF_Times.mcworld`. Abra no Minecraft Bedrock (1.21.80 ou mais novo). O mundo começa no modo Sobrevivência.
**Seed:** `-650865072457599494`

## O que tem
- **Spawn do vídeo:** a construção de deepslate e ametista do vídeo "Minecraft Server Spawn Build Tutorial". É construída sozinha uns 5 segundos depois do primeiro jogador entrar.
- **Spawn indestrutível:**
  - Ninguém quebra nem coloca blocos na área (exceto no criativo).
  - Explosões não afetam o spawn.
  - A cada 2 minutos, ou logo depois de um pistão ser ativado por perto, o spawn é restaurado automaticamente.
- **2 times:** Vermelho e Azul. Cada jogador novo vai para o time com menos gente, e o nome aparece colorido com o time. Não dá para causar dano em quem é do seu time.
- **Botão do timer:** fica no pilar no meio da fonte. O PvP começa desligado. Quando alguém aperta o botão:
  - começa uma contagem de 1 hora, com uma barra no topo da tela;
  - ninguém é teletransportado, cada um continua onde está;
  - quando a contagem acaba, o PvP é liberado.
- **Repetidores proibidos:**
  - a receita foi desativada;
  - o item some do inventário;
  - qualquer repetidor colocado no mundo vira ar.

## Comandos de admin (precisam de cheats/operador)
- `/scriptevent af:time <jogador> <vermelho|azul>`: troca o time de um jogador.
- `/scriptevent af:resetar_timer`: desliga o PvP e reativa o botão.
- `/scriptevent af:reparar`: restaura o spawn na hora.

## Gerar de novo
`python3 fonte/make.py <pasta_saida>`
