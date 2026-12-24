# Spectate (`spec-lang-spectate`)

A pure-Spec Suit GUI application built directly against a sibling [`spec-lang`](../spec-lang) checkout so changes can co-develop and push improvements into Spec's standard library and tooling.

## Directory Layout

Clone this repository alongside `spec-lang`:

```text
Projects/
├── spec-lang/
└── spec-lang-spectate/
```

`spec-lang-spectate.json` resolves libraries and tools directly from `../spec-lang`:

- **Standard library** (`base:*`): `../spec-lang/stdlib/src`
- **Compiler & sysinternals** (`base:sysinternal:*`): `../spec-lang/compiler/src`
- **Tooling** (`base:tooling:*`): `../spec-lang/tooling/src`
- **Unit test framework** (`specunit:*`): `../spec-lang/utilities/specunit/src`
- **Compiler**: `../spec-lang/bin/spec`
- **Linter**: `../spec-lang/bin/speclint`

Because `ToolchainConfig` prefers manifest `sourceDirs` over `SPEC_HOME` and `~/.config/spec/toolchain.json`, builds, tests, and lint runs automatically pick up local edits in `../spec-lang`.

## Commands

Run from the root of `spec-lang-spectate`:

```bash
# Build
../spec-lang/bin/specbuild -c spec-lang-spectate.json build

# Build and run
../spec-lang/bin/specbuild -c spec-lang-spectate.json run

# Run tests
../spec-lang/bin/specunit -s ../spec-lang/bin/spec -S src -S ../spec-lang/stdlib/src -S ../spec-lang/compiler/src -S ../spec-lang/tooling/src -S ../spec-lang/utilities/specunit/src -t tests

# Lint
../spec-lang/bin/speclint src tests
```

## Architecture & Agent References

This project follows Spec's CIMV architecture and style guide:

- `AGENTS.md` — Agent rules and sibling `spec-lang` paths
- `ARCHITECTURE-SPEC.md` — CIMV architecture standard
- `docs/STYLE-GUIDE.md` — Formatting, naming, and SpecDoc conventions
- `KNOWLEDGE-SPEC.md` — Language syntax, types, and stdlib reference
- `KNOWLEDGE-SPECDEV.md` — Compiler, linter, and `SpecUnit` conventions
- `SPEC-DEBUGGING.md` — Debugging toolchain (`specdbg`) and crash triage

## License

See [LICENSE](LICENSE).
