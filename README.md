# AriAI website

A static Persian/English showcase and download site for the [AriAI Android app](https://github.com/redxbox/ariai). No build step or runtime dependencies. Serve the repository root, for example:

```sh
python3 -m http.server 8080
```

Open `http://localhost:8080/`. English (LTR) is the first-visit default, including for browsers with a Persian locale. Use the visible فارسی / English button to switch, or `?lang=fa` for Persian RTL and `?lang=en` for English. An explicit URL choice takes precedence over the saved preference; browser locale is never used. The language button remembers the choice locally when storage is available; internal links also carry it. Initial HTML declares English and LTR, so first visits never need to render Persian before English. Without JavaScript, English content and downloads remain accessible. The existing privacy policy stays in English and is identified as such.

## Content and assets

- Feature and Android requirements were checked against app commit [`48f53b2`](https://github.com/redxbox/ariai/tree/48f53b2d83b6e8a7ea58876393570cdd465468d4), particularly its README, Gradle configuration and manifest. Capabilities in source may differ from published builds. Minimum Android: 8.0 / API 26.
- The GitHub Releases API returned no public releases on November 30, 2026. Download actions deliberately use the real [Releases page](https://github.com/redxbox/ariai/releases), with no fabricated version, asset name or APK URL. This also works after publication without a site update. Recheck publication status when reviewing or updating this copy.
- Cafe Bazaar, Myket and Google Play are **coming soon**, with no listing links. Add only confirmed published URLs later.
- `assets/ariai-logo.png` uses the user-approved white cypress/mountain/crescent artwork on its original black background. The supplied 1024px PNG was cropped to `(192, 174, 834, 780)` and centered on a 642px square black canvas; the internal artwork was not redrawn or recolored. `favicon.png` is a 64px reduction of this same asset. This approved website branding replaces the earlier app-repository icon; it does not imply that the Android binary has changed. No app screenshots were available. The surrounding orbit is decorative website artwork, not an app screenshot.
- Vazirmatn is served locally, with its SIL Open Font License in `assets/FONT-LICENSE.txt`. No external font requests or analytics were added.
- Existing canonical URLs, titles, description/social/robots metadata and JSON-LD are retained. `robots.txt`, `sitemap.xml` and privacy policy text are preserved. The favicon uses the newly approved branding. Existing GitHub contact destinations are retained. No hosting, email, DNS or Cloudflare configuration is changed.

## Android dependency: opening the installed app

**There is currently no supported general app launch link.** The inspected `MainActivity` only declares `MAIN` / `LAUNCHER`. The sole browsable URI, `com.ariai.app://oauth2redirect`, belongs to AppAuth's OAuth callback receiver; it must never be used as a generic launch button. The website offers manual home-screen/app-drawer instructions instead. It does not detect installation or use timers, guessed intents, package-launch workarounds or OAuth callbacks.

To enable a future verified HTTPS App Link, the Android maintainers must first:

1. Agree on a dedicated route, for example **a future** `https://ariai.codes/open` route (not implemented or advertised by this site). Add an intent filter to the exported launch activity with `android:autoVerify="true"`, action `android.intent.action.VIEW`, categories `android.intent.category.DEFAULT` and `android.intent.category.BROWSABLE`, and a data element with `android:scheme="https"`, `android:host="ariai.codes"`, `android:path="/open"`.
2. Handle that exact route safely in cold starts and `onNewIntent`, opening the normal app home without creating a conversation, importing settings, executing tools or accepting arbitrary redirects. Keep the OAuth receiver separate.
3. Supply the **real SHA-256 certificate fingerprint(s) for the distributed release signing certificate**, along with the confirmed application ID (`com.ariai.app` in the inspected source). If Play App Signing is used later, use the app-signing certificate, not the upload certificate. No fingerprint can be inferred from the source code.
4. Arrange a separately reviewed website change to serve `/.well-known/assetlinks.json` over HTTPS with HTTP 200, JSON content type, no redirect or authentication, relation `delegate_permission/common.handle_all_urls`, namespace `android_app`, the confirmed package and the real certificate fingerprints. Do not replace existing verification records. Add a useful web fallback at the agreed route, then add an explicit user-activated open link while keeping downloads independently accessible.
5. Release the Android change and verify domain association on a device with the actual signed build, e.g. `adb shell pm verify-app-links --re-verify com.ariai.app`, `adb shell pm get-app-links com.ariai.app`, then exercise a normal HTTPS VIEW intent for the agreed URL. Test cold/warm app starts, unsupported browsers, uninstalled devices and user-disabled link handling. Android/browser/user settings determine whether the app opens; web code cannot reliably detect installation.

This repository does not edit the Android app or publish domain association. No production deployment, merge or infrastructure change is part of this redesign.

## Review checks

```sh
node --check site.js
python3 scripts/check-site.py
```

Browser review should cover both languages, desktop and narrow mobile layouts, menu open/close/Escape, keyboard focus, FAQ disclosure, language persistence and release-link destinations. The site remains plain HTML/CSS/JavaScript; use the existing Cloudflare Pages setup after review.
