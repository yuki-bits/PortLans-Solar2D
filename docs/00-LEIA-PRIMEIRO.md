# 00 — Guia de port Solar2D para portáteis Linux

Esta documentação guarda o conhecimento prático que fez um jogo Solar2D
rodar bem em portáteis Linux (R36S/ArkOS/dArkOS e Anbernic RG35XX Plus/H/2024
com Knulli). O objetivo é servir de base para futuros ports de jogos feitos na
engine **Solar2D** (antigo Corona SDK).

Este material foi escrito com base no que foi realmente feito e testado no
projeto de referência. Não promete que todo jogo Solar2D vai funcionar sem
ajuste, mas mostra o caminho que funcionou, os problemas reais e as correções
aplicadas.

## Arquivos

1. `01-visao-geral-do-port.md` — o que é um port Solar2D e a estratégia.
2. `02-como-o-jogo-solar2d-funciona.md` — anatomia do APK/jogo (resource.car, Lua, assets).
3. `03-preparacao-do-ambiente-e-build.md` — ambiente, glibc, rootfs compatível, CMake, dependências.
4. `04-gl4es-sdl2-video.md` — vídeo: gl4es, SDL2, EGL/GLES, KMSDRM, por que a tela fica preta.
5. `05-entrada-controles-e-analogicos.md` — evdev/js, mapeamento, perfis R36S/H700, calibragem.
6. `06-plugins-stubs-e-save.md` — neutralizar plugins Android e fazer o save funcionar.
7. `07-mascaras-graficos-e-bugs-visuais.md` — bug da máscara/cooldown e o que evitar.
8. `08-empacotamento-launcher-e-entrega.md` — estrutura do pacote, run.sh, launchers, zip, hash.
9. `09-checklist-e-erros-para-evitar.md` — lista direta do que fazer e do que NÃO fazer.
10. `10-comandos-uteis.md` — comandos de diagnóstico, build e teste.
11. `11-tutorial-passo-a-passo.md` — tutorial completo, do APK ao pacote final.
12. `12-compatibilidade-aparelhos.md` — matriz por aparelho/CFW, testado x esperado.
13. `13-causas-de-crash-e-tela-preta.md` — sintoma, causa provável e correção.
14. `14-creditos-e-licencas.md` — créditos e licenças das ferramentas.
15. `15-hashes-e-versoes.md` — versões e hashes da build de referência.
16. `16-mapa-do-projeto.md` — mapa dos arquivos do projeto de referência.
17. `17-perguntas-frequentes.md` — respostas rápidas para os problemas mais comuns.

## Regra de ouro

O jogo original é Lua + assets. **Não reescreva o jogo.** Faça o engine/player
rodar o jogo, e neutralize o que é exclusivo de Android (ads, IAP, login,
notificações, loja).

## Créditos do port de referência

- Jogo: os arquivos originais do seu jogo.
- Port Linux ARM64: Yuki Bits.
- Engine: Solar2D / Corona SDK.
- Componentes usados no port: gl4es (ptitSeb), SDL2 (KMSDRM), FreeType,
  libpng, zlib, OpenAL, OpenSSL, SQLite, curl/GnuTLS.
- Scripts do PortMaster (`control.txt`) usados só para detectar CFW/ambiente;
  o runtime do PortMaster não é necessário para jogar.
