"""Copy text to the Windows clipboard, keeping Unicode intact."""
import os
import subprocess
import tempfile


def copy(text):
    """Return True if the text reached the clipboard."""
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(suffix=".txt")
        os.close(fd)
        with open(tmp, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        safe = tmp.replace("'", "''")
        cmd = ["powershell", "-NoProfile", "-Command",
               f"Get-Content -Raw -Encoding UTF8 -LiteralPath '{safe}' | Set-Clipboard"]
        return subprocess.run(cmd, capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False
    finally:
        if tmp:
            try:
                os.unlink(tmp)
            except OSError:
                pass
