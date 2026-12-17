"""packagename - {{SUMMARY}}"""

from importlib.metadata import PackageNotFoundError, version

from .core import hello

try:
    __version__ = version("packagename")
except PackageNotFoundError:  # running from a source tree without install
    __version__ = "0.0.0+unknown"

__all__ = ["hello", "__version__"]
