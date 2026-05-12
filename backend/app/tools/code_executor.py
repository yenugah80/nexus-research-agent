import asyncio
import sys
import traceback
from io import StringIO


async def run_python(code: str, timeout: int = 30) -> str:
    """
    Execute Python code in a restricted subprocess with a timeout.
    Returns captured stdout/stderr.
    """
    # Wrap code to capture output cleanly
    wrapped = f"""
import sys
from io import StringIO
_buf = StringIO()
sys.stdout = _buf
sys.stderr = _buf
try:
{_indent(code)}
except Exception as _e:
    print(f"[EXECUTION ERROR] {{type(_e).__name__}}: {{_e}}")
    import traceback
    traceback.print_exc()
finally:
    sys.stdout = sys.__stdout__
    sys.stderr = sys.__stderr__
    print(_buf.getvalue())
"""

    try:
        proc = await asyncio.create_subprocess_exec(
            sys.executable,
            "-c",
            wrapped,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
        output = stdout.decode() + stderr.decode()
        return output.strip()[:4000]
    except asyncio.TimeoutError:
        proc.kill()
        return f"[TIMEOUT] Code execution exceeded {timeout}s limit."
    except Exception as exc:
        return f"[EXECUTOR ERROR] {exc}"


def _indent(code: str, spaces: int = 4) -> str:
    return "\n".join(" " * spaces + line for line in code.splitlines())
