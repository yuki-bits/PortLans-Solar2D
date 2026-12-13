# 01 — Visão geral do port

## O que é este port

Este é um port de um jogo Android feito com **Corona SDK / Solar2D**. Jogos dessa
engine normalmente são:

- scripts Lua (muitas vezes compilados em bytecode `.lu`) dentro de `resource.car`;
- assets soltos (imagens, áudio, fontes) dentro do APK;
- plugins nativos para Android/iOS (ads, IAP, analytics, login etc.).

Para rodar em um portátil Linux ARM64 sem Android, a estratégia foi:

1. **Extrair** o APK e o `resource.car`.
2. **Compilar** o player Linux da Solar2D para `aarch64`.
3. **Adaptar o player** para framebuffer/KMS + GLES (gl4es) + controles de gamepad.
4. **Injetar stubs Lua** para substituir plugins Android.
5. **Empacotar** binário + libs + assets + launchers + save.

## O que deu certo

- Usar o código-fonte da Solar2D e compilar o alvo `Solar2D` (player standalone).
- Rodar no Linux com SDL2 + OpenGL traduzido por **gl4es** para GLES2 no Mali.
- Ler controles por **evdev** (`/dev/input/event*`) com fallback para `js*`.
- Fazer o save funcionar com um stub funcional de `plugin.openssl` (não só "vazio").
- Resolver vídeo por aparelho/modo (`system`, `pan4elec`, `bigpemu`, `bundled`).

## O que normalmente quebra

- **glibc nova demais**: binário compilado no Ubuntu novo não abre no CFW antigo.
- **Sem X11**: o ambiente do portátil não tem desktop X11; precisa SDL2 KMSDRM/evdev.
- **GPU é GLES, não GL desktop**: precisa gl4es e configuração certa.
- **Plugins Android**: o jogo chama APIs que não existem no Linux.
- **Controles diferentes por aparelho**: R36S, RG35XX H, RG35XX 2024, H700 variam.
- **Formato de textura/máscara**: diferenças do port Linux podem quebrar efeitos.

## Estrutura mental

Pense em 3 camadas:

1. **Jogo** (Lua + assets): mexer o mínimo possível.
2. **Engine/player** (Solar2D C++): corrigir incompatibilidades reais.
3. **Launcher/pacote** (shell + libs): escolher vídeo/áudio/controle por aparelho.

Quando algo falha, descubra em qual camada está antes de mexer.
