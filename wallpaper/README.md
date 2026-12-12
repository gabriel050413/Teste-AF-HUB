# Crimson Rain: wallpaper animado para o Wallpaper Engine

Wallpaper **web** (HTML + WebGL), com tudo calculado em tempo real:

| Efeito | Detalhe |
|---|---|
| Cabelo ao vento | as mechas soltas balançam suavemente |
| Piscar | natural: fecha rápido, segura um instante, abre devagar; às vezes piscada dupla ou meia piscada |
| Céu animado | nuvens e raios de luz em movimento lento |
| Chuva | 3 camadas de chuva, só do lado de fora do vidro |
| Lanternas | tremulam de leve |
| Trovão | a cada 14–40 s, um relâmpago no céu com flashes brancos piscando |
| Pétalas | flutuando com o vento |
| Mouse | a câmera inclina na direção do mouse, com paralaxe em profundidade (a menina se move mais que o fundo) |
| Clique | ondas (ripple) se espalham pelo vidro a partir do ponto clicado e somem |
| Relógio | hora exata (com segundos), dia da semana, dia, mês e ano, na fonte **Anurati**, atrás da menina e distorcido pelo ripple |
| Música | canto inferior esquerdo, com capa, título, artista, barra de progresso e estado tocando/pausado |

## Instalação

1. Copie a pasta `wallpaper/` inteira para o PC.
2. No Wallpaper Engine: **Wallpaper Editor → Create Wallpaper** → selecione o arquivo `index.html`
   *(ou coloque a pasta em `...\steamapps\common\wallpaper_engine\projects\myprojects\` e ela aparece na lista).*
3. Pronto. As opções (chuva, câmera, trovões, pétalas, segundos, 12h, música, idioma) ficam no painel lateral.

## Fonte Anurati

Já vem incluída em `fonts/Anurati-Regular.otf` (licença do autor: uso gratuito, inclusive comercial).
O relógio é desenhado dentro do WebGL: fica **atrás da menina** (o cabelo passa na frente) e é **distorcido pelo ripple** quando você clica.

## Música que está tocando

Usa o *Media Integration* do Wallpaper Engine (Spotify, YouTube no navegador, players do Windows etc.):

**Wallpaper Engine → Configurações → Geral → ative "Media Integration"** (em algumas versões fica em *Plugins*).

O card aparece sozinho quando algo começa a tocar e some quando para.
Para ver um exemplo no navegador, abra `index.html?demo=1` com um servidor local (`python -m http.server`).

## Mouse

Para a câmera e as bolhas funcionarem: **Configurações → Geral → "Mouse input" ativado**, para o Wallpaper Engine repassar o mouse ao wallpaper.

## Arquivos

- `index.html`: o wallpaper inteiro (shader + relógio + música)
- `scene.jpg`: a arte original
- `girl.png`: recorte da menina (o relógio fica atrás dela)
- `fonts/Anurati-Regular.otf`: fonte do relógio
- `mask.png`: máscaras (R = cabelo que balança, G = lado de fora do vidro, B = profundidade para a paralaxe)
- `tools/make_mask.py`: gera o `mask.png` e o `girl.png` a partir da arte (`python make_mask.py scene.jpg mask.png girl.png`)
- `preview.gif`: prévia animada (também usada como miniatura no Wallpaper Engine)
