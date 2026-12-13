# 14 — Créditos e licenças

## Jogo

- **Jogo original**: todos os direitos pertencem ao autor original.
- O port não redistribui o jogo como se fosse próprio; os assets pertencem
  ao autor original.

## Port

- **Yuki Bits** — port e adaptação Linux ARM64.

## Engine e componentes

| Componente | Uso no port | Licença (consultar o projeto oficial) |
|---|---|---|
| Solar2D / Corona SDK | engine que executa o jogo | MIT (Solar2D é open source) |
| gl4es (ptitSeb) | tradução OpenGL → GLES | MIT |
| SDL2 | vídeo, áudio, entrada, KMSDRM | zlib |
| FreeType | rasterização de fontes | FTL (FreeType License) |
| libpng | leitura de PNG | libpng/zlib-style |
| zlib | compressão | zlib |
| OpenAL Soft | áudio | LGPL |
| OpenSSL | cripto/save (quando aplicável) | OpenSSL/SSLeay (1.1.x) |
| SQLite | preferências/banco local | domínio público |
| curl | rede (quando aplicável) | MIT-like |
| GnuTLS | TLS (quando aplicável) | LGPL |
| libjpeg | JPEG | IJG |
| PortMaster (control.txt) | detecção de CFW/ambiente | scripts do projeto PortMaster |

## Observações de licença

- As licenças acima são as mais comuns para cada projeto; **confirme no
  repositório oficial** da versão usada antes de redistribuir.
- Bibliotecas LGPL (OpenAL, GnuTLS) exigem atenção se você modificar o
  código ou fizer link estático.
- O código do engine Solar2D é aberto; mantenha os avisos de copyright.
- Não remova créditos do jogo, do port ou das ferramentas.
- Se distribuir para terceiros, inclua este documento de créditos.

## Ferramentas de desenvolvimento usadas

- CMake, Ninja, GCC (toolchain eoan).
- Python 3 (scripts de extração/empacotamento).
- `aarch64-linux-gnu-objdump`, `nm`, `readelf` (diagnóstico).
- Git (código da engine/gl4es).
