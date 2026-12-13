# 09 — Checklist e erros para evitar

Esta é a parte mais prática: o que fazer e o que **não** fazer.

## Checklist de um port novo

### Jogo / APK
- [ ] Extrair APK.
- [ ] Localizar `resource.car`.
- [ ] Extrair scripts `.lu` e conferir se são bytecode válido.
- [ ] Copiar TODOS os assets soltos.
- [ ] Listar plugins usados pelo jogo.
- [ ] Identificar módulos críticos (save/cripto).

### Engine
- [ ] Compilar alvo `Solar2D` para aarch64.
- [ ] Garantir glibc máxima compatível com o aparelho (aqui: GLIBC_2.29).
- [ ] Testar se o binário abre no ambiente alvo.
- [ ] Conferir dependências (`ldd`) e empacotar as necessárias.

### Vídeo
- [ ] Ter gl4es (`libGL.so.1` e, se preciso, `libEGL.so.1`).
- [ ] Testar modo de vídeo por aparelho.
- [ ] Medir pixel do GL **e** do framebuffer.
- [ ] Ter fallback automático.
- [ ] Não confiar em heurística sem teste real.

### Entrada
- [ ] Ler evdev primeiro; js como fallback.
- [ ] Logar códigos de botão.
- [ ] Ter `input-map.txt`.
- [ ] Ter `axis-map.txt` e calibragem.
- [ ] Testar Start/Select e combo de saída.

### Plugins/save
- [ ] Stubs para ads/IAP/analytics/etc.
- [ ] Stub funcional para openssl/save.
- [ ] Testar persistência (fechar/abrir).

### Pacote
- [ ] Launcher com `unset LD_PRELOAD`.
- [ ] `HOME=save`.
- [ ] Log sempre com rotação.
- [ ] Zip com +x correto.
- [ ] Hash e LEIA-ME.
- [ ] Sem arquivos de dev/anotações no zip.

## Erros que causam crash ou tela preta

### 1) Compilar com glibc nova
**Sintoma:** `GLIBC_2.xx not found`, binário nem inicia.
**Evitar:** compilar no rootfs compatível; conferir com `objdump -T`.

### 2) `LD_PRELOAD` do CFW com banner do gl4es
**Sintoma:** `EXIT CODE 127`, caminho com `LIBGL: Initialising gl4es`,
`No such file or directory`.
**Evitar:** `unset LD_PRELOAD` + `LIBGL_NOBANNER=1` antes de qualquer `$(...)`.

### 3) Usar SDL2 errada no modo errado
**Sintoma:** `kmsdrm not available`, `Couldn't initialize SDL`, exit 139.
**Evitar:** `system` usa SDL2 do firmware; `bundled` usa SDL2 empacotada.

### 4) Forçar bundled em R36S
**Sintoma:** áudio e tela preta, `EGL_BAD_DISPLAY`.
**Evitar:** testar modos e memorizar; não adivinhar.

### 5) Falta de `LIBGL_NOTEST` no Mali
**Sintoma:** tela preta no modo pan4elec/G350.
**Evitar:** manter `LIBGL_NOTEST=1` nesse modo.

### 6) ImGui vazando estado GL
**Sintoma:** depois do wizard, jogo só com áudio/tela preta.
**Evitar:** salvar/restaurar todo estado GL ao redor do draw.

### 7) ImGui sem atlas de fonte
**Sintoma:** SIGSEGV em `ImGui::NewFrame` no wizard.
**Evitar:** construir atlas/fonte e ter fail-safe se `TexID==0`.

### 8) Stub de openssl vazio
**Sintoma:** crash/erro no save, `attempt to concatenate a nil value`.
**Evitar:** stub funcional com `version()` retornando valores seguros.

### 9) Máscara grayscale como RGBA
**Sintoma:** barra de cooldown/faixas erradas.
**Evitar:** `kMask` -> `kLuminance` (1 byte/pixel).

### 10) Ler só `js*` no RG35XX 2024
**Sintoma:** Start/Select não funcionam.
**Evitar:** evdev + `input-map.txt`.

### 11) Roubar L2/R2 no RG35XX 2024
**Sintoma:** ombros deixam de funcionar ou Start duplica.
**Evitar:** só mapear L2/R2 para Start/Select se o aparelho não tiver
BTN_SELECT/BTN_START reais.

### 12) Calibragem automática bloqueante
**Sintoma:** jogo não começa; wizard invisível.
**Evitar:** calibragem manual por padrão; auto só sob flag.

### 13) `left_y=both` expandindo para X
**Sintoma:** analógico vertical move para os lados.
**Evitar:** expandir `both` conforme o campo (`left_x` vs `left_y`).

### 14) Copiar o libdir inteiro do sysroot
**Sintoma:** quebra `ls`, `tail`, comandos do CFW.
**Evitar:** copiar só libs necessárias.

### 15) Zip sem +x
**Sintoma:** permission denied ao rodar.
**Evitar:** gerar zip com modos explícitos.

## Coisas que NÃO são a causa (neste projeto)

Foram investigadas e descartadas:
- hash/asset da máscara original;
- `resource.car`;
- `libGL.so.1` específico;
- diferença de precisão de shader;
- bloco de shader da máscara.

Ou seja: não perca tempo culpando isso sem evidência.

## Regra final

Sempre separe:
1. o que é o jogo;
2. o que é o engine;
3. o que é o launcher/ambiente.

Corrija na camada certa. Teste no aparelho. Registre o resultado.
