# Créditos e licenças

## Jogo de referência

- **Only One** — **Rebel Binary** (autor original).
- Os assets e o jogo **não** são distribuídos neste repositório. Todos os
  direitos continuam com o autor original.

## Port

- **Yuki Bits** — port e adaptação para Linux ARM64, incluindo engine,
  launcher, entrada, stubs e empacotamento.

## Engine e componentes

| Componente | Uso no port | Licença (confirme no projeto oficial) |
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
| PortMaster (`control.txt`) | apenas detecção de CFW/ambiente | scripts do projeto PortMaster |

## Ferramentas de desenvolvimento

- CMake, Ninja e GCC (toolchain compatível com o CFW alvo).
- Python 3 (extração e empacotamento).
- `aarch64-linux-gnu-objdump`, `nm`, `readelf` (diagnóstico).
- Git (código da engine e do gl4es).

## Observações de licença

- As licenças acima são as mais comuns para cada projeto. **Confirme no
  repositório oficial** da versão usada antes de redistribuir.
- Bibliotecas LGPL (OpenAL, GnuTLS) exigem atenção se você modificar o código
  ou fizer link estático.
- O código do engine Solar2D é aberto; mantenha os avisos de copyright.
- Não remova créditos do jogo, do port ou das ferramentas.
- Se distribuir a documentação ou o extrator, inclua este arquivo e a licença
  MIT do repositório.

## Licença deste repositório

A documentação e o `tools/car_extract.py` estão sob **MIT** (veja
[LICENSE](LICENSE)). O jogo, seus assets e nomes pertencem aos seus autores e
**não** estão cobertos por essa licença.
