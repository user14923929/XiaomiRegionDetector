# Xiaomi Region Detector (XRD)

Enter a Xiaomi build number, get the firmware region. That is all XRD does.

Works with the Xiaomi ecosystem: Xiaomi, Redmi, POCO, Black Shark and others,
as long as the build number follows the Xiaomi format.

## Editions

| Edition | Language | Platforms |
|---|---|---|
| Android | Kotlin | Android 5.0+ (minSdk 21) |
| CLI | Python 3.8+ | Linux, Windows, macOS |

Both editions read the same region database: [`core/regions.json`](core/regions.json).

## Supported regions

| Code | Region |
|---|---|
| MI | Global |
| EU | EEA (Europe) |
| RU | Russia |
| ID | Indonesia |
| IN | India |
| CN | China |
| TR | Turkey |
| TW | Taiwan |
| JP | Japan |

Unknown or malformed codes produce an error, never a guess.

## How it works

A Xiaomi stable build number ends with a 7-letter tail:

```text
V14.0.5.0.TKLMIXM
          | |  | |
          | |  | +-- operator code (XM)
          | |  +---- region code   (MI)  <- extracted
          | +------- device code   (KL)
          +--------- Android letter (T)
```

XRD matches the whole `V…`/`OS…` format and reads only the region slot.
It does not search for letters anywhere in the string.

## CLI

```bash
cd cli
pip install .          # or: pipx install .
xrd decode "V14.0.5.0.TKLMIXM"
xrd --help
xrd --version
```

```text
Xiaomi Region Detector

Build: V14.0.5.0.TKLMIXM
Region Code: MI
Region: Global
```

Without installing: `PYTHONPATH=cli/src python -m xrd decode "V14.0.5.0.TKLMIXM"`.

### Read from a device via ADB

```bash
xrd useadb                                   # adb from PATH
xrd useadb --path "/usr/bin/adb"             # Linux
xrd useadb --path "C:\Android\platform-tools\adb.exe"   # Windows
xrd useadb --path "/opt/homebrew/bin/adb"    # macOS
xrd useadb --serial SERIAL                   # when several devices are connected
```

XRD runs only `adb devices` and `adb shell getprop`. It reads
`ro.build.version.incremental`, and if that is empty, `ro.build.display.id`.
It does not use `adb root`, install ADB or change anything on the device.

Handled errors: ADB not found, no device, several devices (they are listed),
`unauthorized`, `offline`, build number unreadable or not recognized.

### Packaging

```bash
# Arch / AUR (xiaomi-region-detector)
cd packaging/aur && makepkg -si

# Debian / Ubuntu (run from the repository root)
sudo apt install build-essential debhelper dh-python python3-all
dpkg-buildpackage -us -uc -b
sudo apt install ../xiaomi-region-detector_1.1.0-1_all.deb
```

Before publishing, replace `sha256sums=('SKIP')` in the PKGBUILD (`updpkgsums`)
and the placeholder maintainer e-mail in `PKGBUILD` and `debian/`.

### Fastboot (best effort)

```bash
xrd usefastboot                      # fastboot from PATH
xrd usefastboot --path "/path/to/fastboot"
xrd usefastboot --serial SERIAL
```

Runs only `fastboot devices` and `fastboot getvar all` (read-only) and looks for a
value in the Xiaomi build number format. **Standard fastboot variables do not
contain the Android build number**, so on most devices this reports that nothing
was found. Use `xrd useadb` with the device booted into Android instead.
If `xrd useadb` finds no device but one is in fastboot mode, it says so.

### Tests

```bash
cd cli
python -m unittest discover -s tests -v
```

## Android

The launcher icon is an adaptive vector icon with PNG fallbacks for Android 5-7.
The source is [`assets/icon.svg`](assets/icon.svg).

```bash
cd android
gradle wrapper --gradle-version 8.5   # once; AGP 8.2 does not work with Gradle 9
./gradlew assembleDebug
./gradlew test
```

The app pre-fills the device's own build number (`Build.VERSION.INCREMENTAL`)
and also accepts manual input. `gradle.properties` pins JDK 17 for AGP; adjust
the path to your system.

`core/regions.json` is bundled into the APK as an asset at build time.
The app has no network permission, ads, accounts or telemetry.

### Manufacturer check

On start the app checks `Build.MANUFACTURER`. If it equals `Xiaomi`
(case-insensitive) the app runs. Otherwise it shows an "Unsupported device"
screen and closes with `finish()`. No other property is checked.

## Releases (GitHub Actions)

Pushing a tag like `v1.0.1` builds a `.deb` and an APK and attaches them to a GitHub release:

```bash
git tag v1.0.1 && git push origin v1.0.1
```

The version is taken from the tag. The APK is signed when these repository secrets exist:
`ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`.
Without them a debug-signed APK is published instead.

The Android application ID is `org.user14923929.xrd`.

## Limitations

- `xrd usefastboot` works only if the bootloader reports a build number (most do not).
- Only the standard Xiaomi stable build format is parsed (`V…` for MIUI,
  `OS…` for HyperOS). Other formats (dev/beta builds, custom ROMs) are rejected.
- Only the region codes in the table above are known. Others are reported as unknown.
- **Android:** some devices in the Xiaomi ecosystem report a manufacturer other than
  `Xiaomi` and will be rejected by the strict check. Use the CLI or manual
  lookup for those devices.
- The region is read from the build number. XRD does not verify firmware authenticity
  and does not detect bootloader or root state.

## License

GPL-3.0. See [LICENSE](LICENSE).
