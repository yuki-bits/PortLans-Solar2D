# PortLans Solar2D — base de conhecimento de ports

> **Status:** documentação real, escrita a partir de um port concluído
> (**Only One**) para **R36S/ArkOS/dArkOS** e **Anbernic RG35XX Plus/H/2024
> com Knulli**. Ainda **não** é um motor automatizado de ports.

Base de conhecimento aberta sobre como fazer um jogo **Solar2D / Corona SDK**
rodar em portáteis Linux ARM64, sem Android e sem X11: extração do APK,
compilação do player, gl4es + SDL2 + KMSDRM, controles por evdev, stubs de
plugins Android, save, correção de máscaras, empacotamento e diagnóstico de
tela preta/crash.

> **English (short):** Practical knowledge base for porting Solar2D / Corona
> SDK games to ARM64 Linux handhelds (R36S/ArkOS, Anbernic/Knulli), written
> from a real, tested port. Personal use only; no game files are distributed.

---

## Antes de tudo: leia isto

- **Uso pessoal.** O conhecimento aqui serve para você portar a **sua cópia**
  do jogo para o **seu** aparelho.
- **Não envie** ports gerados ao PortMaster nem a catálogos públicos.
- Este repositório **não inclui jogos, assets, APKs, binários do jogo nem
  chaves**. Só documentação e uma ferramenta de extração.
- Os direitos do jogo **Only One** pertencem a **Rebel Binary**. O port de
  referência foi feito por **Yuki Bits**.
- Cada jogo Solar2D é diferente: plugins, versão da engine e assets mudam o
  resultado. Não existe garantia universal de compatibilidade.

---

## Comece por aqui

| # | Documento | Conteúdo |
|---|---|---|
| 00 | [Leia primeiro](docs/00-LEIA-PRIMEIRO.md) | visão geral, arquivos e regra de ouro |
| 01 | [Visão geral do port](docs/01-visao-geral-do-port.md) | as 3 camadas: jogo, engine, launcher |
| 02 | [Como o jogo Solar2D funciona](docs/02-como-o-jogo-solar2d-funciona.md) | APK, `resource.car`, Lua/bytecode, assets |
| 03 | [Ambiente e build](docs/03-preparacao-do-ambiente-e-build.md) | glibc, rootfs compatível, CMake, dependências |
| 04 | [gl4es, SDL2 e vídeo](docs/04-gl4es-sdl2-video.md) | EGL/GLES, KMSDRM, modos de vídeo, tela preta |
| 05 | [Entrada e analógicos](docs/05-entrada-controles-e-analogicos.md) | evdev/js, perfis, `axis-map`, calibragem |
| 06 | [Plugins, stubs e save](docs/06-plugins-stubs-e-save.md) | stubs Android e `plugin.openssl` funcional |
| 07 | [Máscaras e bugs visuais](docs/07-mascaras-graficos-e-bugs-visuais.md) | bug do cooldown e formato de textura |
| 08 | [Empacotamento e entrega](docs/08-empacotamento-launcher-e-entrega.md) | `run.sh`, fallback, `LD_PRELOAD`, zip e hash |
| 09 | [Checklist e erros a evitar](docs/09-checklist-e-erros-para-evitar.md) | o que fazer e o que **não** fazer |
| 10 | [Comandos úteis](docs/10-comandos-uteis.md) | build, testes, logs, `evtest`, hashes |
| 11 | [Tutorial passo a passo](docs/11-tutorial-passo-a-passo.md) | do APK ao pacote final, em 10 etapas |
| 12 | [Compatibilidade por aparelho](docs/12-compatibilidade-aparelhos.md) | matriz testado x esperado |
| 13 | [Crash e tela preta](docs/13-causas-de-crash-e-tela-preta.md) | sintoma, causa, correção, confirmação |
| 14 | [Créditos e licenças](docs/14-creditos-e-licencas.md) | jogo, port, engine e bibliotecas |
| 15 | [Hashes e versões](docs/15-hashes-e-versoes.md) | build de referência (v7) |
| 16 | [Mapa do projeto](docs/16-mapa-do-projeto.md) | onde ficava cada arquivo |
| 17 | [Perguntas frequentes](docs/17-perguntas-frequentes.md) | respostas rápidas para problemas comuns |

Atalhos:

- **Primeira vez?** Leia o [tutorial completo](docs/11-tutorial-passo-a-passo.md).
- **Tela preta?** Vá direto para [crash e tela preta](docs/13-causas-de-crash-e-tela-preta.md).
- **Vai empacotar?** Use o [checklist](docs/09-checklist-e-erros-para-evitar.md).
- **Quer saber se funciona no seu aparelho?** Veja [compatibilidade](docs/12-compatibilidade-aparelhos.md).

---

## O que funcionou no port de referência

- Compilar o alvo **`Solar2D`** (player standalone) da engine para `aarch64`,
  com **glibc máxima 2.29**.
- Rodar no Linux com **SDL2 + gl4es** (OpenGL desktop traduzido para GLES2 no
  Mali), sem X11, usando KMSDRM ou a pilha gráfica do firmware.
- Ler controles por **evdev** (`/dev/input/event*`), com fallback para `js*`.
- Fazer o save funcionar com um **stub funcional de `plugin.openssl`**.
- Escolher o modo de vídeo por aparelho e **testar de verdade** na primeira
  abertura no R36S (`bigpemu` → `pan4elec` → `bundled`).
- Corrigir a **máscara grayscale** da barra de cooldown (`kMask` →
  `kLuminance`, 1 byte por pixel).
- Empacotar com launcher que limpa `LD_PRELOAD`, define `HOME=save` e mantém
  log com rotação.

Aparelhos usados nos testes:

| Aparelho / CFW | Situação documentada |
|---|---|
| R36S / ArkOS / dArkOS | imagem, controles e saída testados |
| Anbernic RG35XX Plus / Knulli (H700) | vídeo `system` OK na v5/v6 |
| RG35XX 2024 sem analógico / Knulli | D-pad e Start/Select (314/315) por evdev |
| Pan4ELEC (ex.: G350) | modo `pan4elec` + `LIBGL_NOTEST=1` |

A correção da máscara da v7 ainda precisa de confirmação no hardware. Leia a
[matriz completa](docs/12-compatibilidade-aparelhos.md) antes de prometer
compatibilidade.

---

## As três camadas

1. **Jogo** (Lua + assets): mexa o mínimo possível.
2. **Engine/player** (Solar2D C++): corrija só incompatibilidades reais.
3. **Launcher/pacote** (shell + libs): escolha vídeo, áudio e controle por
   aparelho.

Quando algo falha, descubra **em qual camada** está antes de mexer. O jogo é
Lua + assets: o trabalho real é o engine e o ambiente.

---

## Regras de ouro

1. Compile com **glibc compatível** com o CFW (aqui: `GLIBC_2.29`).
2. **Não rode `platform/linux/setup_dev.sh` cegamente** (puxa GTK/X11/WebKit).
3. Leia **evdev antes de `js*`**; aparelhos podem separar Start/Select em
   `gpio-keys`.
4. **Não force `bundled` no R36S**: teste os modos e memorize o que funciona.
5. **Salve e restaure o estado GL** ao redor do desenho do ImGui.
6. No Linux, **`kMask` é 1 byte/pixel**: use `kLuminance`, não `kRGBA`.
7. Antes de qualquer `$(...)` no launcher: **`unset LD_PRELOAD`** e
   **`LIBGL_NOBANNER=1`**.
8. Não coloque anotações internas, jogos ou assets no pacote de entrega.

---

## Erros que mais custam tempo

| Sintoma | Causa comum | Onde está a correção |
|---|---|---|
| não abre, `GLIBC_2.xx not found` | build em glibc nova | [03](docs/03-preparacao-do-ambiente-e-build.md) |
| `EXIT CODE 127`, caminho com `LIBGL: Initialising gl4es` | `LD_PRELOAD` do CFW + banner no stdout | [08](docs/08-empacotamento-launcher-e-entrega.md) |
| áudio toca, tela preta | modo de vídeo errado | [04](docs/04-gl4es-sdl2-video.md) |
| tela preta depois do wizard | ImGui vazando estado GL | [04](docs/04-gl4es-sdl2-video.md) |
| barra de cooldown com faixa | máscara 1 byte/pixel lida como RGBA | [07](docs/07-mascaras-graficos-e-bugs-visuais.md) |
| save quebrado | stub de openssl vazio ou HOME errado | [06](docs/06-plugins-stubs-e-save.md) |
| Start/Select não funcionam | leitura só de `js*` | [05](docs/05-entrada-controles-e-analogicos.md) |

A lista completa, com 15 causas de crash/tela preta, está em
[09](docs/09-checklist-e-erros-para-evitar.md) e
[13](docs/13-causas-de-crash-e-tela-preta.md).

---

## Estrutura do repositório

```text
PortLans-Solar2D/
├── README.md                 # este arquivo
├── COMPATIBILIDADE.md        # resumo por aparelho/CFW
├── CHANGELOG.md              # versões do port de referência
├── AGRADECIMENTOS.md         # créditos e licenças
├── docs/                     # base de conhecimento (00 a 17)
├── tools/car_extract.py      # extrator de resource.car
├── index.md                  # página inicial da wiki
├── _config.yml               # configuração do GitHub Pages
├── _layouts/default.html     # layout da wiki
└── assets/                   # CSS e favicon da wiki
```

O `tools/car_extract.py` é a única ferramenta executável incluída. Scripts do
projeto de referência que dependem de caminhos locais (`make_dist.sh`, por
exemplo) são descritos na documentação, não copiados.

---

## Wiki

A versão navegável fica em
**https://yuki-bits.github.io/PortLans-Solar2D/** e é gerada pelo GitHub Pages
a partir de `index.md` + `README.md`.

---

## Créditos

- **Jogo de referência:** Only One — **Rebel Binary**.
- **Port Linux ARM64:** **Yuki Bits**.
- **Engine:** **Solar2D / Corona SDK** (open source).
- **Componentes:** gl4es (ptitSeb), SDL2, FreeType, libpng, zlib, OpenAL,
  OpenSSL, SQLite, curl/GnuTLS.
- Scripts do **PortMaster** (`control.txt`) foram usados apenas para detectar
  CFW/ambiente; o runtime do PortMaster **não** é necessário para jogar.

Detalhes e licenças em [AGRADECIMENTOS.md](AGRADECIMENTOS.md) e
[docs/14](docs/14-creditos-e-licencas.md).

---

## Licença

Documentação e ferramenta sob licença **MIT** (veja [LICENSE](LICENSE)).
Os assets e o jogo **não** estão incluídos e continuam pertencendo aos seus
autores.

> Projeto hobista, didático e em evolução. Use apenas jogos que você possui e
> respeite as leis e licenças do seu país.
