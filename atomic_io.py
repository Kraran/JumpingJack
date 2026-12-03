"""Atomic text writes in the destination directory, never in the system temp folder."""
import os
import tempfile
from pathlib import Path


def write_text(path,text,encoding='utf-8'):
    """Write text, then replace the target. A unique temporary file in the same
    directory is flushed and fsynced first; it is deleted if replacement fails."""
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding=encoding,dir=path.parent,
                                         prefix=path.name+'.',suffix='.tmp',delete=False) as stream:
            temporary=Path(stream.name);stream.write(text);stream.flush();os.fsync(stream.fileno())
        os.replace(temporary,path)
    finally:
        if temporary is not None:
            try:temporary.unlink(missing_ok=True)
            except OSError:pass
