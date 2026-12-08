# 11 — Tutorial completo, passo a passo

Este é o roteiro para repetir o processo em outro jogo Solar2D. Siga na ordem.
Cada etapa tem um ponto de verificação.

---

## Etapa 0 — Antes de começar

Você precisa de:

- o APK do jogo;
- o código-fonte da Solar2D (Corona);
- um ambiente de build aarch64 compatível com o CFW alvo;
- o aparelho (ou logs de quem tem);
- boa vontade para testar vídeo e controles.

Ponto de verificação:
- você sabe qual glibc o CFW usa?
- você sabe se o aparelho tem X11? (normalmente não)
- você sabe qual GPU/GLES?

---

## Etapa 1 — Extrair o jogo

1. Extraia o APK.
2. Encontre `assets/resource.car`.
3. Extraia o container.
4. Liste os `.lu` e confirme que são bytecode válido.
5. Copie todos os assets soltos.

```bash
python3 tools/car_extract.py \
  "caminho/assets/resource.car" \
  /tmp/jogo_extraido
```

Ponto de verificação:
- `resource.car` extraído sem erro;
- assets soltos presentes (imagens, sons, fontes);
- `main.lu` existe;
- plugins listados.

---

## Etapa 2 — Entender os plugins

Procure no jogo por `require("plugin.` e `require("ads")`.

Classifique:

1. **Pode ignorar** (ads, analytics, notificações, IAP).
2. **Precisa funcionar** (save/cripto, armazenamento, rede essencial).
3. **Precisa de comportamento** (login, compra que desbloqueia conteúdo).

Para (1): stub genérico.
Para (2): implementação funcional mínima.
Para (3): avaliar se o jogo trava sem; às vezes é preciso simular callback.

Ponto de verificação:
- o jogo abre sem `module not found`;
- save funciona;
- não há crash em chamada de plugin.

---

## Etapa 3 — Preparar o build compatível

1. Obtenha rootfs/toolchain compatível com o CFW (aqui: Ubuntu 19.10/glibc 2.30).
2. Configure o ambiente.
3. Compile o engine.

```bash
cd /root/src/corona
LD_LIBRARY_PATH=/root/eoan-cc-libs ninja -C build-eoan Solar2D -j2
```

Ponto de verificação:

```bash
aarch64-linux-gnu-objdump -T build-eoan/Solar2D \
  | grep -o 'GLIBC_[0-9.]*' | sort -V | tail -1
```

Deve ser ≤ glibc do aparelho.

---

## Etapa 4 — Preparar vídeo (gl4es + SDL2)

1. Compile/obtenha gl4es.
2. Inclua `libGL.so.1` e, se necessário, `libEGL.so.1`.
3. Decida a SDL2 por modo:
   - firmware (`system`);
   - firmware + gl4es (`pan4elec`);
   - gl4es de CFW (`bigpemu`);
   - SDL2 empacotada (`bundled`).

Ponto de verificação:
- teste de vídeo desenha 4 cores;
- pixel do GL bate;
- pixel do framebuffer bate.

Se não bater, não culpe o jogo: resolva o pipeline.

---

## Etapa 5 — Entrada

1. Ler evdev (`event*`).
2. Fallback para `js*`.
3. Mapear botões para nomes lógicos.
4. Mapear eixos do analógico.
5. Criar `input-map.txt` e `axis-map.txt`.
6. Fornecer calibragem manual.

Ponto de verificação:
- D-pad/analógico movem;
- A/B/X/Y funcionam;
- Start/Select funcionam;
- combo de saída funciona.

---

## Etapa 6 — Stubs e bootstrap

1. Coloque `bootstrap.lua` em `Resources/`.
2. Coloque stubs em `Resources/plugin/`.
3. O engine executa o bootstrap antes do app.
4. Teste save (fechar/abrir).

Ponto de verificação:
- sem erro de require;
- save persiste;
- jogo não crasha ao abrir menu de loja/ads (se houver).

---

## Etapa 7 — Corrigir bugs visuais

Se um efeito específico quebra:

1. Identifique o recurso (máscara, shader, textura).
2. Descubra o formato real do buffer no Linux.
3. Garanta que o formato de textura casa com o buffer.
4. Teste em outro efeito parecido.

Caso real deste projeto: `kMask` (1 byte/pixel) precisa de `kLuminance`,
não `kRGBA`.

Ponto de verificação:
- efeito correto;
- nenhum outro efeito quebrou;
- sem crash.

---

## Etapa 8 — Launcher e pacote

1. Crie `run.sh` que escolhe o modo de vídeo.
2. Crie launcher externo com fallback.
3. `unset LD_PRELOAD` + `LIBGL_NOBANNER=1` antes de tudo.
4. `HOME=onlyone/save`.
5. Log com rotação.
6. Empacote binário + libs + Resources + docs.
7. Gere zip com +x.

Ponto de verificação:
- jogo abre pelo menu Ports;
- save fica em `save/`;
- log é gerado;
- fallback de vídeo funciona.

---

## Etapa 9 — Teste no aparelho

Checklist mínimo:

- [ ] boot do jogo;
- [ ] imagem (não só áudio);
- [ ] controles;
- [ ] analógico;
- [ ] Start/Select;
- [ ] saída;
- [ ] save;
- [ ] efeitos visuais (máscaras, cooldown);
- [ ] áudio.

Se falhar:
1. leia `onlyone_boot.log`;
2. veja modo de vídeo;
3. rode “Teste de Video”;
4. colete `video-selftest-*.log`;
5. compare com o que funcionou em outro aparelho.

---

## Etapa 10 — Entrega

1. `entregas/vN/`;
2. zip principal + FALLBACK;
3. `.sha256`;
4. `LEIA-ME.txt` com mudanças e hash;
5. créditos das ferramentas.

Ponto de verificação:
- `unzip -t` OK;
- +x preservado;
- hash confere;
- nenhuma anotação interna no zip.

---

## Tabela de patches comuns no engine Linux

| Problema | Onde geralmente fica | Correção |
|---|---|---|
| Bootstrap antes do app | `Rtt_LinuxContext.cpp` (`LoadApp`) | executar `Resources/bootstrap.lua` |
| ImGui crash sem fonte | `Rtt_LinuxApp.cpp` / `imgui_impl_opengl3.cpp` | construir atlas/fonte; fail-safe |
| ImGui vaza estado GL | renderer do ImGui | salvar/restaurar estado |
| Máscara errada | `Rtt_PlatformBitmapTexture.cpp` | `kMask` -> `kLuminance` |
| Entrada gamepad | `Rtt_LinuxInputDevice.*` | evdev/js, perfis, invert |
| Wizard de analógico | `Rtt_LinuxApp.*` | calibragem manual, fail-safe |
| Init falha retorna 0 | `main.cpp` | retornar exit 1 |
| Destrutor sem contexto | `Rtt_LinuxApp.cpp` | checar nulos |
| Tela preta pós-wizard | renderer ImGui | restaurar viewport/blend/matrix |

---

## Regra final

Se o jogo é Lua + assets, o port é 90% engine/ambiente e 10% jogo.
Corrija primeiro o engine e o launcher. Só mexa no jogo se não houver
alternativa.
