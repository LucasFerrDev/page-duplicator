<p align="center">
  <img src="assets/logo.svg" width="160" alt="Clone Sites logo">
</p>

<h1 align="center">Clone Sites</h1>

<p align="center">
  A graphical interface for downloading a web page and its resources — images,
  styles, scripts, and fonts — to a local folder.
</p>

<p align="center">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-blue.svg">
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Platforms" src="https://img.shields.io/badge/platforms-Windows%20%7C%20Linux-lightgrey">
  <img alt="Status" src="https://img.shields.io/badge/status-active-brightgreen">
</p>

---

## ⚠️ Usage notice

Only use this tool on pages you are authorized to copy. Websites that rely on
authentication, browser-executed JavaScript, or anti-automation protections may
not be fully reproduced.

## ✨ About the project

**Clone Sites** downloads a web page and locally organizes all the resources
required to view it offline: HTML, images, stylesheets, scripts, and fonts. It
provides a simple graphical interface and can also be used directly from the
terminal.

## 📦 Running the binaries

**Windows** — after downloading, run `CloneSites.exe`. Windows may display a
security warning because the executable is not digitally signed. If this
happens, only confirm that you want to run it if you downloaded the file from
this repository.

**Linux (x86_64)** — after downloading, open a terminal in the folder where the
file was saved and run:

```bash
chmod +x CloneSites
./CloneSites
```

## 🖥️ Running during development

Requires **Python 3.10** or later.

```bash
python -m pip install -r requirements.txt
python clone_site_gui.py
```

The original command-line mode is still available:

```bash
python clone_site.py https://example.com ./cloned-page
```

## 🛠️ Building the Windows executable

On Windows, run `build_windows.bat` in Command Prompt or
`.\build_windows.bat` in PowerShell. The final file will be created at
`dist\CloneSites.exe` and will open without a terminal window.

> PyInstaller generates operating-system-specific executables. Therefore, the
> `.exe` must be built on Windows; for Linux or macOS, run PyInstaller on the
> respective operating system.

## 📄 License

This project is licensed under the terms of the **MIT License**. See the
[LICENSE](./LICENSE) file for details.

---

## Download

- [⬇️ Download for Windows (.exe)](./dist/CloneSites.exe?raw=1)
- [⬇️ Download for Linux (x86_64)](./dist/CloneSites?raw=1)
