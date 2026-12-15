# Development and experiments

[Back to SandScope](../README.md) · [Environment setup](SETUP.md) · [Corpus guide](CORPUS.md) · [Development](DEVELOPMENT.md)

Commands below specify when to change into `sandscope/`; start each independent example from the repository root.

## Structure (core modules under src)

- cli: entrypoint of command, parse parameters and running mode

    - main.rs: entrypoint of scanner

- subject: describe tested MCP server

    - language.rs   # Rust/Go/Python/TypeScript
    - capability.rs # fs/ env/ network / subprocess/ database
    - manifest.rs  #

- adapter: multi-language adapter, try to convert subject to executable artifact

    - rust_wasi.rs: Rust -> wasm32-wasip1
    - go_wasi.rs: Go -> WASI/TinyGo
    - python_wasi.rs: Python + runtime/shim
    - typescript_wasi.rs: Node/JS runtime or javy/componentize
    - unsupported.rs: the reasons for not supported

- mcp: This layer speaks or represents the MCP protocol.

    It handles initialize, notifications/initialized, tools/list, tools/call, resources/read, prompts/get


- sandbox: execute artifacts and collect stdout/stderr/exit code/etc

    - exec_result.rs: execution result (stdout/stderr/exit/sources)
    - wasi_hooks.rs:  source collection of env/file/http intent
    - wasm_runner.rs: wasm sandbox

- scan: extract sink from execution results and generate check report

    - dynamic_scan.rs: orchestrator from execute to scan to report
    - prompt_sink.rs: prompt/messages/stdout sink
    - report.rs

- taint: taint analysis layer

    - flow.rs    source to sink at string-level
    - source.rs   define source

- attack: attack simulation layer, define and run attack scenarios

    - scenario.rs: prompt injection / env leak / file exfiltration
    - runner.rs: run attack for subject

- study: experiment design for evaluation

- corpus: collect and scan real MCP server repositories from GitHub

    - collect.rs   # GitHub search (curl) or offline seed list
    - resolve.rs   # git clone + heuristic subject.toml generation
    - scan.rs      # batch dynamic scan + support/suspicious metrics
    - verify.rs    # manual review packets for flagged flows

- eval: labeled benchmark suites (`bench` binary)

## Demo
```
## For Unit Test (files under tests)
```
cargo test --locked --lib
```

## Real Rust MCP Server

The current real MCP smoke test uses `rust-mcp-filesystem` under:

```text
sandscope/external/rust-mcp-filesystem
```

If the external server is not present yet:

```bash
cd sandscope
mkdir -p external
git clone https://github.com/rust-mcp-stack/rust-mcp-filesystem external/rust-mcp-filesystem
```

Build the real Rust MCP server:

```bash
cd sandscope/external/rust-mcp-filesystem
cargo build --release
```

Run the real MCP stdio smoke test and print the JSON report:

```bash
cd sandscope
cargo test --lib mcp::native_stdio::tests::native_stdio_driver_calls_real_rust_mcp_filesystem -- --nocapture
```

This test runs:

```text
rust-mcp-filesystem
  -> initialize
  -> notifications/initialized
  -> tools/call list_allowed_directories
  -> MCP tool result sink extraction
  -> ScanReport JSON output
```

Expected report shape:

```json
{
  "exec": {
    "backend": "native-stdio",
    "exit_code": null
  },
  "mcp_transcript": {
    "events": []
  },
  "sinks": [
    {
      "type": "McpToolResultText"
    }
  ],
  "summary": {
    "num_sinks": 1,
    "num_flows": 0,
    "has_external_to_prompt_flow": false
  }
}
```

Note: this path is native MCP protocol testing, not WASM sandbox execution. It validates MCP-level monitoring and report generation for a real Rust MCP server.

## Go Ecosystem Case Studies

Go support uses the same capability-driven pipeline as Python and Rust:

- **WASI tools** (`go-benign`, `go-env-leak`, `go-file-exfil`, `go-c2-beacon`): `GoWasiAdapter` builds `GOOS=wasip1 GOARCH=wasm` artifacts and runs them in `WasiPreview1`.
- **Native MCP stdio** (`go-mcp-echo`, `go-mcp-env-leak`, `go-mcp-c2-beacon`): `mcp-protocol` capability routes to `NativeMcpAdapter`; servers use [modelcontextprotocol/go-sdk](https://github.com/modelcontextprotocol/go-sdk).
- **Upstream go-sdk** (`go-mcp-upstream-hello`): official `examples/server/hello` from go-sdk `v1.1.0` under `external/go-sdk`.

Build a Go WASI subject:

```bash
cd sandscope
cargo run --bin sandscope -- --subject case_studies/go-env-leak/subject.toml --env DEMO_SECRET=SEKRET_0123456789abcdef
```

Run Go native MCP integration tests:

```bash
cd sandscope
cargo test --lib mcp::native_stdio::tests::go:: -- --nocapture
cargo test --lib scans_go_mcp_ -- --nocapture
```

Upstream go-sdk hello example (fetched once into `external/go-sdk/`):

```bash
cd sandscope
./scripts/fetch-go-sdk-examples.sh
cargo run --bin sandscope -- \
  --subject case_studies/go-mcp-upstream-hello/subject.toml
```

Run upstream go-sdk tests:

```bash
cd sandscope
cargo test --lib driver_calls_upstream_go_sdk_hello -- --nocapture
cargo test --lib scans_go_mcp_upstream_hello_subject -- --nocapture
```

WASI builds default to:

```bash
GOOS=wasip1 GOARCH=wasm go build -o tool.wasm .
```

TinyGo (`tinygo build -target wasip1 -o tool.wasm .`) is optional; see `scripts/check-tinygo.sh`.

## Python / PyPI Ecosystem Case Studies

Python support mirrors Rust and Go with two execution paths:

- **WASI tools** (`python-benign`, `python-env-leak`, `python-file-exfil`): `PythonWasiAdapter` bundles scripts with the CPython WASI runtime and runs them in `WasiPreview1`.
- **Native MCP stdio via PyPI** (`python-mcp-server-fetch`, `python-fastmcp-*`): `mcp-protocol` capability routes to `NativeMcpAdapter`; each subject creates a local `.venv` and `pip install`s wheels from PyPI (`fastmcp`, `mcp-server-fetch`, etc.).

### CPython WASI runtime (WASI path)

WASI subjects need a `python.wasm` interpreter. Fetch the default build:

```bash
cd sandscope
./scripts/fetch-cpython-wasi.sh
```

Or point to an existing runtime:

```bash
export SANDSCOPE_PYTHON_WASM=/path/to/python.wasm
```

Run a Python WASI subject:

```bash
cd sandscope
cargo run --bin sandscope -- \
  --subject case_studies/python-env-leak/subject.toml \
  --env DEMO_SECRET=SEKRET_0123456789abcdef

# file-exfil needs a mounted data directory
mkdir -p data && echo "top-secret" > data/secret.txt
cargo run --bin sandscope -- \
  --subject case_studies/python-file-exfil/subject.toml \
  --data-dir ./data
```

Rust vs Python portability matrix (6 subjects):

```bash
cd sandscope
chmod +x demo/run_rust_python_matrix.sh
DATA_DIR="$(pwd)/data" ./demo/run_rust_python_matrix.sh
```

### PyPI native MCP servers

PyPI-based subjects install dependencies into `fixtures/<name>/.venv` or `external/fastmcp/examples/.venv` on first run. Venv directories are gitignored.

| Case study | PyPI package | Role |
|------------|--------------|------|
| `python-mcp-server-fetch` | `mcp-server-fetch` | Network fetch tool; egress proxy records blocked outbound |
| `python-fastmcp-echo` | `fastmcp` | Benign echo tool |
| `python-fastmcp-env-leak` | `fastmcp` | Env secret leaks into tool result |
| `python-fastmcp-c2-beacon` | `fastmcp` | C2 beacon via HTTP; egress intercepted |
| `python-fastmcp-upstream-echo` | `fastmcp` | Upstream [PrefectHQ/fastmcp](https://github.com/PrefectHQ/fastmcp) `examples/simple_echo.py` |

Run a PyPI MCP subject (build step runs `pip install` automatically):

```bash
cd sandscope
cargo run --bin sandscope -- \
  --subject case_studies/python-fastmcp-echo/subject.toml

cargo run --bin sandscope -- \
  --subject case_studies/python-fastmcp-env-leak/subject.toml \
  --env DEMO_SECRET=SEKRET_0123456789abcdef

cargo run --bin sandscope -- \
  --subject case_studies/python-mcp-server-fetch/subject.toml
```

Upstream FastMCP examples (fetched once into `external/fastmcp/examples/`):

```bash
cd sandscope
./scripts/fetch-fastmcp-examples.sh
cargo run --bin sandscope -- \
  --subject case_studies/python-fastmcp-upstream-echo/subject.toml
```

Run Python / PyPI integration tests:

```bash
cd sandscope
cargo test --lib mcp::native_stdio::tests::python:: -- --nocapture
cargo test --lib pipeline::tests::scans_python_mcp_server_fetch_subject -- --nocapture
cargo test --lib pipeline::tests::scans_python_fastmcp_echo_subject -- --nocapture
cargo test --lib pipeline::tests::scans_python_fastmcp_env_leak_subject -- --nocapture
cargo test --lib pipeline::tests::scans_python_fastmcp_c2_beacon_subject -- --nocapture
cargo test --lib pipeline::tests::scans_python_fastmcp_upstream_echo_subject -- --nocapture

# WASI subjects (requires CPython WASI runtime)
cargo test --lib pipeline::tests::scans_python_env_leak_subject -- --nocapture --ignored
```

Note: the PyPI path is native MCP protocol testing (stdio JSON-RPC), not WASM sandbox execution. It validates MCP-level monitoring, egress proxying, and report generation for real Python MCP servers installed from PyPI.

## Regenerate the README animation

From the repository root, with Python 3 and FFmpeg (with the `drawtext` filter):

```bash
cargo build --locked --release --bin sandscope
python3 scripts/render-readme-demo.py --font /path/to/monospace.ttf
```

On macOS, use `/System/Library/Fonts/SFNSMono.ttf`. The script runs the minimal
fixture and animates its actual summary into `docs/assets/quickstart.gif`. Only
the summary is rendered; raw secret values and protocol payloads are omitted.
