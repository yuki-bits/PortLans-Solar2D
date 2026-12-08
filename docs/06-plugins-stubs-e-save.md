# 06 — Plugins, stubs e save

## O problema

Jogos Solar2D Android costumam usar plugins que não existem no Linux:

- ads (`plugin.admob`)
- compras (`plugin.google.iap.*`, `plugin.amazon.iap`)
- Google Play Games (`plugin.gpgs.*`)
- analytics
- notificações
- Steamworks (no build mobile)
- ATT/privacy iOS/Android
- openssl plugin (às vezes usado por save/crypto)

Se o jogo chamar isso e não houver módulo, pode crashar ou travar.

## Estratégia

Criar stubs Lua em `port/stubs/` e carregar antes do jogo.

Arquivos principais:
- `port/stubs/bootstrap.lua`
- `port/stubs/android_stubs.lua`
- `port/stubs/plugin/*.lua` (stubs específicos)

## Como o bootstrap entra

O engine Linux foi ajustado para executar:

- `Resources/bootstrap.lua` antes do app.

Trecho conceitual (em `Rtt_LinuxContext.cpp`):
- monta caminho `fPathToApp + "/bootstrap.lua"`
- se existir, executa no `VMContext()`.

Isso permite injetar compatibilidade sem mexer no `resource.car`.

## O que o bootstrap faz

1. Coloca a pasta de stubs no `package.path`.
2. Pré-carrega módulos conhecidos em `package.loaded`.
3. Instala um wrapper de `require()` para neutralizar outros `plugin.*`.

Isso garante que:
- o jogo encontre os módulos;
- chamadas comuns não derrubem o runtime.

## Stub genérico

`android_stubs.lua` cria um proxy recursivo:
- qualquer acesso a campo devolve outro proxy;
- qualquer chamada devolve proxy/valor seguro;
- `require()` de plugin Android desconhecido é neutralizado.

Bom para ads/analytics/plugins que podem ser ignorados.

## Save: plugin.openssl NÃO pode ser stub vazio

O jogo usa `plugin.openssl` no sistema de save (`ice.lu`/fluxo de persistência).

Funções usadas:
- `get_cipher("aes-256-cbc")`
- `cipher:encrypt(...)` / `cipher:decrypt(...)`
- `b64(...)` / `unb64(...)`
- `version()`

### Erro que aconteceu

Stub vazio fazia `version()` retornar valor inadequado e causava erro Lua
(`attempt to concatenate a nil value` no `ice.lu`).

### Correção

Implementar stub funcional:
- base64 real;
- cipher pass-through reversível (round-trip íntegro);
- `version()` retorna múltiplos valores seguros.

Isso preserva save sem depender de OpenSSL plugin nativo Android.

## O que NÃO fazer

- Não devolver `nil` onde o jogo espera string/tabela/função.
- Não usar stub genérico para módulo de save/cripto sem testar round-trip.
- Não bloquear o bootstrap com `pcall` mal usado (cuidado com stack/offset de debug).
- Não deixar o stub de openssl quebrar a concatenação de `version()`.

## Como testar stubs

### Teste rápido de require

No ambiente com Lua compatível:

```lua
package.path = ".../port/stubs/?.lua;" .. package.path
require("bootstrap")
require("plugin.admob")
require("plugin.openssl")
```

### Teste do save

- iniciar jogo;
- jogar até gerar progresso;
- fechar;
- abrir de novo;
- confirmar que o progresso continua.

No pacote, o save fica em `onlyone/save/` (HOME apontado pelo launcher).

## Sinais de problema de stub

- erro `module 'plugin.xxx' not found`
- `attempt to index a nil value` ao chamar plugin
- `attempt to concatenate a nil value` (comum em APIs que retornam múltiplos valores)
- save não persiste / reseta / corrompe
