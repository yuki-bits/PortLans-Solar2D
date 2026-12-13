# 02 — Como o jogo Solar2D funciona

## O que vem no APK

Um APK de jogo Solar2D costuma ter:

- `assets/resource.car` — arquivo empacotado com os scripts/recursos do projeto.
- `assets/` — imagens, sons, fontes, configs soltos.
- `classes.dex` — código Android (não é o jogo em si).
- às vezes `lib/` nativo; neste projeto o APK era `base.apk` de App Bundle, sem `lib/`.

O jogo em si é principalmente Lua + assets.

## resource.car

O `resource.car` é um container da Solar2D. Ele guarda arquivos do projeto,
incluindo os `.lu` (Lua). Neste jogo:

- foram extraídas 598 entradas do APK;
- 157 arquivos `.lu` foram encontrados no `resource.car`;
- os `.lu` são bytecode Lua (não texto legível).

Ferramenta incluída neste repositório: `tools/car_extract.py`.

Exemplo:

```bash
python3 tools/car_extract.py "caminho/assets/resource.car" resource_car_extraido
```

Para apenas listar o conteúdo, sem extrair:

```bash
python3 tools/car_extract.py -l "caminho/assets/resource.car"
```

## Lua/bytecode

Os scripts `.lu` eram bytecode Lua 5.1 (32-bit/LuaJIT-friendly no formato do
build). Para inspecionar, use um `luac` compatível com o formato alvo.

No projeto, o `luac` foi compilado da própria árvore da engine:

```bash
make -C /root/src/corona/external/lua-5.1.3/src linux
/root/src/corona/external/lua-5.1.3/src/luac -l -p arquivo.lu | head
```

Observação: bytecode não é igual a código-fonte. Você pode desassemblar para
entender, mas editar exige muito cuidado. Prefira resolver no engine/launcher
quando possível.

## Como o engine carrega o jogo

No port Linux, o fluxo importante foi:

1. O binário recebe o caminho dos `Resources`.
2. `SolarAppContext::LoadApp` inicializa runtime.
3. Carrega a aplicação (`LoadApplication`).
4. Antes do app, executa `bootstrap.lua` se existir em `Resources/`.
5. O jogo roda a partir dos recursos (`main.lu` e companhia).

Arquivo-chave no código:
- `platform/linux/src/Rtt_LinuxContext.cpp` — carrega o bootstrap.

## Assets soltos

Não basta copiar `resource.car`. Copie também os assets soltos do APK
(`Images/`, `Sounds/`, `Music/`, `Fonts/`, etc.) para `Resources/`.

No pacote final, `Resources/` continha o `resource.car` + assets + stubs.

## AppSettings

Se faltar `AppSettings.lua`, pode aparecer warning no log. O `make_dist.sh`
cria um mínimo:

```lua
return {}
```

## O que não fazer

- Não tentar “portar” o jogo reescrevendo a lógica em outra linguagem.
- Não editar bytecode sem necessidade.
- Não apagar arquivos estranhos do jogo sem confirmar: podem ser necessários.
- Não confiar só no `resource.car`; assets soltos importam.
