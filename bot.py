"""NetHackers entry point for the dwarf Valkyrie specialist."""

import os
import tempfile
from pathlib import Path

# Arena episodes can compile the same Numba kernels concurrently.
os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(tempfile.gettempdir()) / f"valkyrie-numba-{os.getpid()}"))

from adapter_valk37f_armor import AutoAscendDriver


def make_agent():
    return AutoAscendDriver()
