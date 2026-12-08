# 07 — Máscaras, gráficos e bugs visuais

## Caso real: barra de cooldown errada

### Sintoma

A barra de cooldown das habilidades aparecia como faixa/degradê incorreto
no R36S e no Anbernic.

No APK Android original funcionava.

### Causa

O jogo usa `graphics.newMask` / `BitmapMask`.

No Linux:
- `LinuxPlatform::CreateBitmap(path, true)` cria `LinuxMaskFileBitmap`;
- essa classe converte para grayscale e grava **1 byte por pixel**;
- formato marcado como `PlatformBitmap::kMask`;
- `PlatformBitmap::BytesPerPixel(kMask) == 1`.

Porém `PlatformBitmapTexture::ConvertFormat` forçava `Texture::kRGBA` sob
`Rtt_LINUX_ENV`. O upload então chamava `glTexImage2D(GL_RGBA, ...)`, lendo
4 bytes por texel de um buffer de 1 byte por pixel. Resultado: o GPU lia
memória além do buffer e amostrava lixo — a faixa do cooldown.

No Android, a mesma conversão caía em `Texture::kLuminance` (1 byte/texel),
que casa com o buffer.

### Correção

Em `librtt/Display/Rtt_PlatformBitmapTexture.cpp`:

```cpp
case PlatformBitmap::kMask:
    result = Texture::kLuminance;
    break;
```

Também no Linux. `Texture::kLuminance` mapeia para `GL_LUMINANCE` e
`Texture::GetSizeInBytes()` assume `w*h*1`.

Detalhe: `GL_LUMINANCE` é core no GLES2 e o shader lê `.r`, que recebe o
cinza.

### O que NÃO foi afetado

- máscara de container (8x8) no Linux: já era `kRGBA`;
- máscara de texto (`LinuxTextBitmap`): já era `kRGBA` com 4 bytes/pixel.

Só `LinuxMaskFileBitmap` usa `kMask`/1 byte.

## Como diagnosticar bug de máscara

1. Confirmar qual bitmap é máscara (`kMask`) e quantos bytes/pixel tem.
2. Confirmar o formato de textura final (`Texture::k*`).
3. Conferir o upload (`glTexImage2D`): formato e tamanho do buffer precisam casar.
4. Testar em outra máscara (ex.: fundo do menu de pausa) para ver se é global.

## Erros comuns de gráfico no port

### Formato de textura não suportado

O engine pode usar `GL_LUMINANCE`, `GL_ALPHA`, etc. Em GLES2:
- `GL_LUMINANCE` existe;
- `GL_ALPHA` não é formato de textura normal;
- `GL_LUMINANCE_ALPHA` existe;
- `GL_RED` é GLES3/extensão.

Se forçar formato errado, pode dar textura preta, lixo ou cor errada.

### gl4es e shaders

O engine pede contexto GLES2, mas foi compilado como desktop GL 2.1.
O gl4es converte shaders/headers. Não assuma que precisão (`lowp/mediump/highp`)
é a causa de bug visual sem testar; o gl4es reescreve cabeçalhos.

### ImGui

O ImGui (usado na calibragem) mexe no estado GL. Se não restaurar
corretamente, o jogo pode desenhar preto ou com blend errado.
Sempre salve/restaure:
- textura ativa/binding;
- array buffer;
- blend equation/func;
- texenv;
- viewport/scissor;
- matrix mode;
- client states.

### Framebuffer x GL

`glReadPixels` pode ler o FBO e dar a cor certa, enquanto o painel está preto.
Por isso o selftest lê também `/dev/fb0`.

## O que NÃO fazer

- Não "corrigir" bug visual trocando assets/hash sem confirmar o formato.
- Não assumir que Android e Linux carregam a mesma textura do mesmo jeito.
- Não mudar `kMask` para `kAlpha` no Linux sem entender o buffer.
- Não culpar o gl4es antes de checar o buffer/formato do engine.
- Não editar asset original do jogo se o problema é o engine.
