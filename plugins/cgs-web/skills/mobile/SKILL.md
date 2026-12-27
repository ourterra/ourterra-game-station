---
name: mobile
description: Wrap a web game as iOS and Android apps with Capacitor 9 and prepare store builds.
---

# Web game to iOS and Android (Capacitor 9)

Requirements, checked December 2026: Node 24+, Xcode 27+ on a Mac for iOS, Android Studio 2026.1.4+. Apps run on iOS 16+ and Android 8+ and target Android API 37. Re-check https://capacitorjs.com/docs before upgrading.

Ask before installing packages. In a project whose `npm run build` writes `dist/`:

```bash
npm i @capacitor/core@9 @capacitor/android@9 @capacitor/ios@9
```

```bash
npm i -D @capacitor/cli@9
```

```bash
npx cap init "My Game" com.example.mygame --web-dir dist
```

```bash
npm run build && npx cap add android && npx cap add ios && npx cap sync
```

`npx cap open android` or `npx cap open ios` opens the native project. After every web change: `npm run build && npx cap sync`.

## Make it behave like an app

- Pause and mute when the app goes to the background; handle the Android back button (`@capacitor/app`).
- Respect safe areas and the home indicator; lock orientation in the native settings.
- Test on real devices: WebView performance differs from desktop browsers.

## Stores

- Apple rejects thin website wrappers (App Review Guideline 4.2). A game that works offline with touch controls is fine; a link to a website is not.
- Signing certificates, keystores and uploads are the person's actions. Keep keystores and passwords out of git.
- Current requirements: `cgs-core:release`.
