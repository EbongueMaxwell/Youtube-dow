from cx_Freeze import setup, Executable

# Dependencies are automatically detected, but it might need fine tuning.
build_exe_options = {
    "packages": ["flask", "flask_cors", "youtube_downloader"],
    "include_files": ["front/", "youtube_downloader.py"],
}

# GUI applications require a different base on Windows (the default is for a console application).
base = None

setup(
    name="YouTube Downloader",
    version="1.0",
    description="A YouTube downloader web app",
    options={"build_exe": build_exe_options},
    executables=[Executable("app.py", base=base)],
)