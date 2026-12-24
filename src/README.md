# `specLangSpectate`

Root package and composition root for **Spectate System Monitor**, a pure-Spec CIMV desktop application built on `base:suit`, `base:stitch`, `base:wardrobe`, and `base:chart`.

> Related guides: [Project README](../README.md) · [Full Architecture Guide](../README-FULL.md) · [Coordinators](coordinator/README.md) · [Interfaces](coordinator/interfaces/README.md) · [Models](model/README.md) · [Views](view/README.md) · [Utilities & Adapters](util/README.md) · [Symbol Guides (`DOCS.md`)](DOCS.md)

---

## Package Map

| Package | Role in CIMV | Guide |
|---|---|---|
| `specLangSpectate` | Composition root (`Main`) wiring concrete adapters, coordinators, timer samplers, and `AppView` | [`Main.spec`](Main.spec) |
| `specLangSpectate:coordinator:interfaces` | Narrow UI capability contracts (`I*Coordinator`) and outbound I/O ports (`I*Provider`, `I*SettingsStore`) | [`coordinator/interfaces/README.md`](coordinator/interfaces/README.md) |
| `specLangSpectate:coordinator` | All state, reactive `base:signal` emitters, formatting, filtering, and intent handlers | [`coordinator/README.md`](coordinator/README.md) |
| `specLangSpectate:model` | Plain thread-safe telemetry snapshots and immutable view-row DTOs | [`model/README.md`](model/README.md) |
| `specLangSpectate:view` | 100% pure declarative `SuitView` and tab sub-views (zero logic, zero I/O, zero loops) | [`view/README.md`](view/README.md) |
| `specLangSpectate:util` | Stateless formatting/matching helpers, domain enums, and concrete OS/JSON adapters | [`util/README.md`](util/README.md) |

---

## Key Types

- [`Main`](Main.spec) — Application entry point and composition root. Instantiates concrete OS providers, wires the four Coordinators to `AppView`, runs a `Time:setInterval` background sampler inside a `ThreadScope`, drains lock-free `SyncQueue`s (`>>T<<`) on the UI thread in `onBeforeRenderUi`, and tears down timers and `SignalBag` subscriptions via `Defer:push`.
