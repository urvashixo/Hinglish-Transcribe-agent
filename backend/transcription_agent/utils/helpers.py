import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

_FFMPEG_PATH: str | None = None
_FFMPEG_SEARCHED: bool = False


def _ensure_ffmpeg_on_path() -> None:
    exe = shutil.which("ffmpeg")
    if exe:
        return
    ffmpeg_dir = os.path.dirname(find_ffmpeg())
    if ffmpeg_dir:
        os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ.get("PATH", "")


def find_ffmpeg() -> str:
    global _FFMPEG_PATH
    if _FFMPEG_PATH:
        return _FFMPEG_PATH

    exe = shutil.which("ffmpeg")
    if exe:
        _FFMPEG_PATH = exe
        return exe

    winget_root = Path(os.path.expandvars(
        r"%LOCALAPPDATA%\Microsoft\WinGet\Packages"
    ))
    if winget_root.is_dir():
        for pkg_dir in winget_root.iterdir():
            if "ffmpeg" in pkg_dir.name.lower() or "gyan" in pkg_dir.name.lower():
                for candidate in pkg_dir.rglob("ffmpeg.exe"):
                    _FFMPEG_PATH = str(candidate)
                    os.environ["PATH"] = os.path.dirname(_FFMPEG_PATH) + os.pathsep + os.environ.get("PATH", "")
                    return _FFMPEG_PATH

    static_paths = [
        r"C:\ffmpeg\bin\ffmpeg.exe",
        r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
    ]
    for path in static_paths:
        if os.path.isfile(path):
            _FFMPEG_PATH = path
            return path

    raise RuntimeError(
        "ffmpeg not found. Install it via 'winget install ffmpeg' "
        "or download from https://ffmpeg.org/download.html"
    )


def run_ffmpeg(args: list[str]) -> subprocess.CompletedProcess:
    cmd = [find_ffmpeg(), *args]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"ffmpeg failed (code {result.returncode}): {result.stderr.strip()}"
        )
    return result


def validate_file(file_path: str, max_size_mb: int = 500, supported_formats: Optional[list[str]] = None) -> bool:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    if not path.is_file():
        raise ValueError(f"Not a file: {file_path}")

    if supported_formats and path.suffix.lower() not in supported_formats:
        raise ValueError(
            f"Unsupported format: {path.suffix}. "
            f"Supported: {', '.join(supported_formats)}"
        )

    file_size = os.path.getsize(file_path)
    max_bytes = max_size_mb * 1024 * 1024
    if file_size > max_bytes:
        raise ValueError(
            f"File too large: {file_size / (1024 * 1024):.1f}MB "
            f"(max: {max_size_mb}MB)"
        )

    return True


def get_file_size(file_path: str) -> int:
    return os.path.getsize(file_path)


def get_temp_path(suffix: str = ".wav") -> str:
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    return path


def clean_temp_files(paths: list[str]) -> None:
    for path in paths:
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass


def format_duration(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = seconds % 60
    if hours > 0:
        return f"{hours}h {minutes}m {secs:.1f}s"
    elif minutes > 0:
        return f"{minutes}m {secs:.1f}s"
    else:
        return f"{secs:.1f}s"
