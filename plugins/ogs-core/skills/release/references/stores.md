# Store and platform requirements

Checked 2026-12-27. Requirements change several times a year: open the linked official page before every submission and record the date in `production/release.md`.

## Apple App Store (iOS, iPadOS)

- Since 2026-04-28 uploads must be built with Xcode 26 or later using an iOS 26 SDK or later.
- From April 2027 uploads must be built with Xcode 27 and the iOS 27 and iPadOS 27 SDK or later, and iOS and iPadOS apps must target iOS 15 or later (iOS 13 or later is required now).
- Needs a Mac with Xcode, an Apple Developer Program membership, signing, app privacy answers, age rating answers, screenshots, TestFlight test on a real device.
- Official: https://developer.apple.com/news/upcoming-requirements/ and https://developer.apple.com/app-store/submissions/

## Google Play (Android)

- Since 2026-08-31 new apps and updates must target Android 16 (API level 36) or higher (Wear OS and Android Automotive OS: API 35).
- Ship an Android App Bundle (AAB) with Play App Signing, fill the Data safety form and content rating, run the required testing track.
- Official: https://support.google.com/googleplay/android-developer/answer/11926878

## Steam

- Steam Direct fee of 100 USD per game, recouped after 1,000 USD adjusted gross revenue.
- Wait at least 30 days between paying the fee and release, and keep a public Coming Soon page for at least two weeks before release.
- Content Survey before review. Disclose generative AI used for content players see or hear (art, sound, text, localization). Since January 2026 behind-the-scenes productivity tools need no disclosure.
- Upload builds with SteamPipe (`steamcmd` and a build script per depot). Keep credentials out of the repository.
- Official: https://partner.steamgames.com/steamdirect and https://partner.steamgames.com/doc/store/releasing

## itch.io

- Upload with butler: `butler push <build folder> <user>/<game>:<channel>`; channel names such as `windows`, `linux`, `osx`, `html5` set the platform tags.
- HTML5: the zip needs `index.html` at its root. Enable "SharedArrayBuffer support" only if the build uses threads.
- Official: https://itch.io/docs/butler/

## macOS outside the App Store

Sign with a Developer ID certificate, enable the hardened runtime, notarize with `notarytool`, staple the ticket, test on a second Mac.

## Windows outside a store

Zip or installer. Unsigned builds trigger SmartScreen warnings; code signing reduces them over time.
