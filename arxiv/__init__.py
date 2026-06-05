""".. include:: ../README.md"""

from __future__ import annotations

import logging

from importlib.metadata import PackageNotFoundError, version

from . import _feed
from ._feed import ParsedFeed
from arxiv._result import Result, Author, Link
from arxiv._client import Client
from arxiv._search import Search

logger = logging.getLogger(__name__)

try:
    __version__ = version("arxiv")
except PackageNotFoundError:
    __version__ = "0.0.0+unknown"





