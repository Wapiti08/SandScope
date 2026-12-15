# Environment setup

[Back to SandScope](../README.md) · [Environment setup](SETUP.md) · [Corpus guide](CORPUS.md) · [Development](DEVELOPMENT.md)

Commands below specify when to change into `sandscope/`; start each independent example from the repository root.

## Dependency

Core scanner (always required):

```bash
rustc --version          # stable Rust toolchain
cargo --version
rustup target add wasm32-wasip1   # Rust WASI case studies and fixtures
```

| Ecosystem | Required for | Install / verify |
|-----------|--------------|------------------|
| **Rust** | WASI tools, `rust-mcp-filesystem` | `rustup target add wasm32-wasip1` |
| **Go** | WASI + native MCP (`go-sdk`) | `go version` — ≥ 1.21 (wasip1); ≥ 1.23 (go-sdk fixtures) |
| **Python** | WASI + PyPI MCP (`fastmcp`, etc.) | `python3 --version` — ≥ 3.10; `python3 -m venv` must work |
| **Node.js / npm** | TypeScript native MCP + Javy | `node --version` — ≥ 18; `npm --version` |
| **Javy** | TypeScript WASI (`javy compile`) | see below |
| **TinyGo** | optional Go WASI backend | `./scripts/check-tinygo.sh` |

### Go

```bash
go version   # >= 1.21 for wasip1; >= 1.23 for go-sdk MCP fixtures
```

WASI builds default to `GOOS=wasip1 GOARCH=wasm go build -o tool.wasm .`. TinyGo is optional:

```bash
cd sandscope
./scripts/check-tinygo.sh
```

### Python

```bash
python3 --version                    # >= 3.10 recommended
python3 -m venv /tmp/venv-check      # ensure venv module works
rm -rf /tmp/venv-check
```

WASI subjects need a CPython `python.wasm` runtime (fetched once):

```bash
cd sandscope
./scripts/fetch-cpython-wasi.sh
# or: export SANDSCOPE_PYTHON_WASM=/path/to/python.wasm
```

PyPI MCP subjects run `pip install` into per-fixture `.venv` on first build; no global `pip install` required.

### TypeScript / npm

Native MCP fixtures (`ts-mcp-*`) need Node and npm. Dependencies install into `fixtures/<name>/node_modules` on first run.

```bash
node --version   # >= 18 recommended
npm --version
```

Upstream typescript-sdk examples (optional):

```bash
cd sandscope
./scripts/fetch-typescript-sdk-examples.sh
```

### Javy (TypeScript WASI)

TypeScript WASI case studies compile JS to `tool.wasm` with Javy:

```bash
brew install javy
javy --version   # e.g. javy-v3.x
```

Or use the repo check script:

```bash
cd sandscope
./scripts/check-javy.sh
```

Build command used by subjects:

```bash
javy compile -o tool.wasm main.js
```

Notes:

- Javy does not expose `process.env` or WASI file APIs to JS. For TypeScript WASI subjects in this repo,
  the scanner injects a small JSON object via **stdin** so the JS tool can simulate reading env vars and
  `/data/secret.txt`.
- The injected JSON shape is:

```json
{"env":{"DEMO_SECRET":"..."}, "files":{"/data/secret.txt":"..."}}
```

- TypeScript WASI case studies live under:
  - `case_studies/ts-benign`
  - `case_studies/ts-env-leak`
  - `case_studies/ts-file-exfil`
  - `case_studies/ts-c2-beacon`

### External assets (fetched on demand)

These are not global installs; scripts clone or download into `sandscope/external/` when you run upstream case studies or tests:

| Script | Purpose |
|--------|---------|
| `./scripts/fetch-cpython-wasi.sh` | CPython WASI `python.wasm` |
| `./scripts/fetch-go-sdk-examples.sh` | go-sdk `examples/server/hello` |
| `./scripts/fetch-fastmcp-examples.sh` | PrefectHQ/fastmcp examples |
| `./scripts/fetch-typescript-sdk-examples.sh` | modelcontextprotocol/typescript-sdk |

Rust `rust-mcp-filesystem` is cloned manually; see [Real Rust MCP Server](DEVELOPMENT.md#real-rust-mcp-server).
