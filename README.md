# RobRunAlarm


> **Disclaimer:** This is an unofficial, fan-made open-source project and is not affiliated with, endorsed by, or connected to Kefir or the developers of **ROB RUN**.
>
> This tool uses Optical Character Recognition (OCR) to read visual information from the screen and does **not** modify game files, inject code, read/write process memory, or intercept network traffic.
>
> However, third-party automation and monitoring tools may still violate the game's Terms and Conditions (including rules regarding unauthorized software, scripts, or gaining an unfair advantage) and **could result in account penalties, including temporary or permanent bans (up to 5 years per Kefir's rules)**.
>
> This software is provided **"as is"** for educational and experimental purposes only. **Use it at your own risk.** The author takes no responsibility for any account suspensions, lost progress, or other consequences resulting from the use of this tool.

RobRunAlarm is a Windows desktop utility that watches the visible Rob Run game window for the in-game base-raid banner and sends repeated alerts to an ntfy topic while the banner remains active. It is an unofficial community project and is not affiliated with the game developer.

## What the app does

- Captures the game window on the local PC while monitoring is enabled. Detection (red-banner checks and Windows OCR) runs locally; screenshots are not uploaded.
- Sends alert and test messages only to the ntfy server and topic configured by the user. The alert text is `YOUR BASE IS BEING RAIDED 🚨🚨🚨`.
- Saves settings, including the ntfy topic, in `config.json` beside the app and in `%LOCALAPPDATA%\RobRunAlarm\config.json`. These files are plain text and must not be shared or committed.
- Saves an ROI preview only when the user requests it, at `%LOCALAPPDATA%\RobRunAlarm\debug_roi.png`.
- Can optionally add or remove a `RobRunAlarm` value under the current Windows user's `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` key when the autostart setting is changed. The app does not require administrator rights.
- Does not include Discord or Telegram integration, analytics, or an updater.

The app only monitors the foreground game window; minimize or switch away from the game and monitoring pauses. Alerts depend on the game, network, ntfy server, and phone notification settings. This tool cannot guarantee delivery or prevent every raid.

## Download and verify

Download the release archive from the [GitHub Releases page](https://github.com/bisoniasty/RobRunAlarm-release-1.0/releases). New GitHub Actions build artifacts include a `SHA256SUMS.txt` file so you can verify the executable before running it. Windows may show a SmartScreen or antivirus warning because the executable is not signed with a trusted publisher certificate. That warning is not proof of malware, and this project cannot guarantee that every antivirus product will classify the file identically. Review the source and build it yourself if you prefer.

## Build from source

Requirements: Windows 10/11, Python 3.12, and an internet connection to install the pinned packages.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm RobRunAlarm.spec
```

The executable is created at `dist/RobRunAlarm.exe`. GitHub Actions also builds the app from source on pushes and pull requests; its build artifact is available on the workflow run page. See [README.txt](README.txt) for setup instructions in Polish, English, Spanish, French, German, and Russian.

## Project files

- `alarm.py` — GUI, local capture, monitoring loop, configuration, ntfy sender.
- `raid_banner_detector.py` — raid-banner detection logic.
- `alert_text.py` — local Windows OCR support.
- `translations.py` — six UI languages.
- `RobRunAlarm.spec` — the single PyInstaller build configuration.
- `requirements.txt` — pinned Python dependencies.

This project is licensed under the [MIT License](LICENSE). You may use, modify, distribute, sublicense, and sell copies of the project, provided the copyright and permission notice are included. The software is provided without warranty. Third-party dependencies retain their own licenses.

## Reporting a concern

If you believe a release is unsafe or behaves differently from this description, open a GitHub issue with the release version, detection details, and (if possible) a hash or antivirus report. Do not post your `config.json`, ntfy topic, or screenshots containing private information.

> This project is licensed under the [MIT License](LICENSE).
