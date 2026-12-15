# SandScope

![Rust](https://img.shields.io/badge/Rust-1.93%2B-orange.svg)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![Platforms](https://img.shields.io/badge/platforms-Linux%20%7C%20macOS%20%7C%20Windows-gold.svg)

**See what MCP tools expose to your agent.** SandScope runs tools, captures runtime
and MCP protocol evidence, and detects observed flows from environment variables,
files, and network responses into LLM-visible outputs.

![SandScope demo: scan the built-in WASM fixture and find one environment-to-tool-result flow](docs/assets/quickstart.gif)

The demo uses a synthetic secret and the checked-in WASM fixture. Follow the same
steps below to reproduce it.

> **Alpha preview:** CLI and JSON contracts may change. Native MCP servers need
> OS- or VM-level isolation; they do not run inside the WASM sandbox. Read the
> [threat model](THREAT_MODEL.md) before scanning untrusted code. Reports can
> contain secrets and captured protocol payloads.

## Quick start

From the repository root, with **Rust 1.93+** installed:

```bash
cargo build --locked --release --bin sandscope
./examples/minimal.sh > report.json
# Requires jq to display the summary:
jq '.summary' report.json
```

The fixture is already compiled; no extra language runtimes or WASI target are
needed for this example. Expected summary:

```json
{
  "num_sources": 1,
  "num_sinks": 2,
  "num_flows": 1,
  "has_external_to_prompt_flow": true
}
```

This means the example's `DEMO_SECRET` appeared in a tool result. A detected flow
is evidence to review, **not a confirmed vulnerability**. Inspect the details:

```bash
jq '.flows' report.json
```

## Other installation options

- **Prebuilt binaries:** download a platform archive from
  [GitHub Releases](https://github.com/Wapiti08/sandscope/releases), verify it
  against the attached `SHA256SUMS`, and extract it. Run `./sandscope --version`;
  on Linux/macOS, `./examples/minimal.sh` runs the bundled example.
- **Docker:** from this repository, scan the bundled fixture with:

```bash
docker run --rm \
  -v "$PWD/sandscope/fixtures/tool_return_secret_tool:/work:ro" \
  ghcr.io/wapiti08/sandscope:v0.1.0-alpha.2 \
  --wasm /work/tool.wasm \
  --env DEMO_SECRET=EXAMPLE_ONLY_0123456789abcdef
```

## Scan your own tool

For a WASM/WASI artifact (replace the path with your tool):

```bash
./target/release/sandscope \
  --wasm path/to/tool.wasm \
  --env DEMO_SECRET=EXAMPLE_ONLY_0123456789abcdef > report.json
```

For a source project or native MCP server, use a `subject.toml` manifest. This Go
example requires Go 1.21+ and builds the fixture before scanning:

```bash
cd sandscope
../target/release/sandscope \
  --subject case_studies/go-env-leak/subject.toml \
  --env DEMO_SECRET=EXAMPLE_ONLY_0123456789abcdef > report.json
```

Use the [ecosystem examples](docs/DEVELOPMENT.md) as manifest templates and check
[environment setup](docs/SETUP.md) for the runtimes your subject needs.
Run `sandscope --help` using your installed binary for all CLI options.

## Choose your workflow

| Goal | Entry point | Guide |
|------|-------------|-------|
| Scan one tool or server | `sandscope --wasm` / `--subject` | [Examples](docs/DEVELOPMENT.md) |
| Scan a collection of GitHub MCP servers | `corpus` | [Corpus guide](docs/CORPUS.md) |
| Evaluate labeled case studies | `bench` | [Benchmark](BENCHMARK.md) |
| Understand the JSON report | `summary`, `flows`, `mcp_transcript` | [Report schema](schema/README.md) |
| Develop or run experiments | Source layout and test commands | [Development](docs/DEVELOPMENT.md) |

## Research and project information

Accepted at **Conference on Software Supply Chain Offensive Research and Ecosystem
Defenses (SCORED '26)**:
[SandScope: A Behavioral Audit Layer for MCP Tools in LLM Agent Supply Chains](https://arxiv.org/pdf/2601.01241).

[Threat model](THREAT_MODEL.md) · [Changelog](CHANGELOG.md) ·
[Release notes](RELEASE_NOTES.md) · [Release guide](RELEASING.md) · [MIT license](LICENSE)
