# Pomodoro (Local Desktop App)

A simple Pomodoro timer you can run locally on your PC using Python and Tkinter.

## Option 1: Run from Python

1. Ensure Python 3.9+ is installed.
2. From this folder, run:

```bash
python3 pomodoro_app.py
```

> On Windows, `python pomodoro_app.py` is usually enough.

## Option 2: Build a Windows `.exe` (double-click to run)

If you want a direct executable (no need to run the script each time):

1. Open this project folder on your Windows PC.
2. Double-click `build_windows_exe.bat`.
3. Wait for it to finish.
4. Use the generated file at:

```text
dist\Pomodoro.exe
```

After that, you can launch the timer by double-clicking `Pomodoro.exe`.

## Features

- Focus and break cycles (Pomodoro-style)
- Auto-switch between work and break sessions
- Long break every N completed focus sessions
- Start, pause, reset, and skip controls
- Editable settings (saved to `pomodoro_config.json`)

## Config

When you click **Apply Settings**, your values are saved to `pomodoro_config.json` in this project directory.
