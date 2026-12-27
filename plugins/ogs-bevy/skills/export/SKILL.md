---
name: export
description: Build a Bevy game for Windows, macOS, Linux and the browser (WebAssembly).
argument-hint: "[desktop|web]"
---

# Export a Bevy game

Run `ogs-bevy:test` first.

## Desktop

Build each system on that system (or in CI):

```bash
cargo build --release
```

Ship the binary from `target/release/` together with the `assets/` folder, when there is one, next to it. macOS apps for other people must be bundled, signed and notarized; unsigned Windows programs show SmartScreen warnings.

## Web

```bash
rustup target add wasm32-unknown-unknown
cargo build --profile wasm-release --target wasm32-unknown-unknown
```

Install `wasm-bindgen-cli` in exactly the version of the `wasm-bindgen` package in `Cargo.lock` (`cargo tree -i wasm-bindgen --target wasm32-unknown-unknown`):

```bash
cargo install wasm-bindgen-cli --version VERSION_FROM_CARGO_LOCK
wasm-bindgen --remove-name-section --remove-producers-section --target web --out-dir web/pkg target/wasm32-unknown-unknown/wasm-release/gem_run.wasm
python3 -m http.server -d web
```

On Windows use `py -3` instead of `python3`.

Copy `assets/` into `web/` if the game loads files. Open `http://localhost:8000`. Even the small starter is a download of about 27 MB, about 6 MB when the web server compresses it: check that hosting does. `wasm-opt -Os` shrinks it further. Sound starts only after a click or key press.

Testing phones: a browser that only emulates the pixel density (a headless test with `deviceScaleFactor`, probably also DevTools device mode) makes pointer input look offset, because the engine reads the real pixel size. Use a real phone, or start Chrome with `--force-device-scale-factor=2`.

## Phones

Bevy can build for iOS and Android (see `examples/mobile` in the Bevy repository). This Station has not verified either.

Publishing and signing are the person's actions: prepare the files and give the exact commands.
