""".. include:: ../README.md"""

from __future__ import annotations

import logging
import time

from importlib.metadata import PackageNotFoundError, version
from urllib.parse import urlencode
from datetime import datetime, timezone
from calendar import timegm
from arxiv._utils import _classname


logger = logging.getLogger(__name__)

try:
    __version__ = version("arxiv")
except PackageNotFoundError:
    __version__ = "0.0.0+unknown"

_DEFAULT_TIME = datetime.min


class Result:
    """
    An entry in an arXiv query results feed.

    See [the arXiv API User's Manual: Details of Atom Results
    Returned](https://arxiv.org/help/api/user-manual#_details_of_atom_results_returned).
    """

    entry_id: str
    """A url of the form `https://arxiv.org/abs/{id}`."""
    updated: datetime
    """When the result was last updated."""
    published: datetime
    """When the result was originally published."""
    title: str
    """The title of the result."""
    authors: list[Author]
    """The result's authors, including any `<arxiv:affiliation>` data."""
    summary: str
    """The result abstract."""
    comment: str | None
    """The authors' comment if present."""
    journal_ref: str | None
    """A journal reference if present."""
    doi: str | None
    """A URL for the resolved DOI to an external resource if present."""
    primary_category: str
    """
    The result's primary arXiv category. See [arXiv: Category
    Taxonomy](https://arxiv.org/category_taxonomy).
    """
    categories: list[str]
    """
    All of the result's categories. See [arXiv: Category
    Taxonomy](https://arxiv.org/category_taxonomy).
    """
    links: list[Link]
    """Up to three URLs associated with this result."""
    pdf_url: str | None
    """The URL of a PDF version of this result if present among links."""

    def __init__(
        self,
        entry_id: str,
        updated: datetime = _DEFAULT_TIME,
        published: datetime = _DEFAULT_TIME,
        title: str = "",
        authors: list[Author] | None = None,
        summary: str = "",
        comment: str = "",
        journal_ref: str = "",
        doi: str = "",
        primary_category: str = "",
        categories: list[str] | None = None,
        links: list[Link] | None = None,
    ):
        """
        Constructs an arXiv search result item.

        In most cases, results are produced by `Client.results`, which parses
        API responses internally.
        """
        self.entry_id = entry_id
        self.updated = updated
        self.published = published
        self.title = title
        self.authors = authors or []
        self.summary = summary
        self.comment = comment
        self.journal_ref = journal_ref
        self.doi = doi
        self.primary_category = primary_category
        self.categories = categories or []
        self.links = links or []
        # Calculated members
        self.pdf_url = Result._get_pdf_url(self.links)

    def __str__(self) -> str:
        return self.entry_id

    def __repr__(self) -> str:
        return (
            "{}(entry_id={}, updated={}, published={}, title={}, authors={}, "
            "summary={}, comment={}, journal_ref={}, doi={}, "
            "primary_category={}, categories={}, links={})"
        ).format(
            _classname(self),
            repr(self.entry_id),
            repr(self.updated),
            repr(self.published),
            repr(self.title),
            repr(self.authors),
            repr(self.summary),
            repr(self.comment),
            repr(self.journal_ref),
            repr(self.doi),
            repr(self.primary_category),
            repr(self.categories),
            repr(self.links),
        )

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Result):
            return self.entry_id == other.entry_id
        return False

    def get_short_id(self) -> str:
        """
        Returns the short ID for this result.

        + If the result URL is `"https://arxiv.org/abs/2107.05580v1"`,
        `result.get_short_id()` returns `2107.05580v1`.

        + If the result URL is `"https://arxiv.org/abs/quant-ph/0201082v1"`,
        `result.get_short_id()` returns `"quant-ph/0201082v1"` (the pre-March
        2007 arXiv identifier format).

        For an explanation of the difference between arXiv's legacy and current
        identifiers, see [Understanding the arXiv
        identifier](https://arxiv.org/help/arxiv_identifier).
        """
        return self.entry_id.split("arxiv.org/abs/")[-1]

    def source_url(self) -> str | None:
        """
        Derives a URL for the source tarfile for this result.
        """
        if self.pdf_url is None:
            return None
        return self.pdf_url.replace("/pdf/", "/src/")

    @staticmethod
    def _get_pdf_url(links: list[Link]) -> str | None:
        """
        Finds the PDF link among a result's links and returns its URL.

        Should only be called once for a given `Result`, in its constructor.
        After construction, the URL should be available in `Result.pdf_url`.
        """
        pdf_urls = [link.href for link in links if link.title == "pdf"]
        if len(pdf_urls) == 0:
            return None
        elif len(pdf_urls) > 1:
            logger.warning("Result has multiple PDF links; using %s", pdf_urls[0])
        return pdf_urls[0]

    @staticmethod
    def _to_datetime(ts: time.struct_time) -> datetime:
        """
        Converts a UTC `time.struct_time` into a time-zone-aware `datetime`.

        Retained as a stable utility for callers that historically relied on
        feedparser's `*_parsed` time tuples; the internal Atom parser produces
        `datetime` objects directly.
        """
        return datetime.fromtimestamp(timegm(ts), tz=timezone.utc)

class Author:
    """
    A light inner class for representing a result's authors.
    """

    name: str
    """The author's name."""
    affiliation: list[str]
    """
    Any `<arxiv:affiliation>` values associated with this author. Most
    results have no affiliation data and this is an empty list; some
    results have one or more affiliation strings per author.

    See https://github.com/lukasschwab/arxiv.py/issues/62.
    """

    def __init__(self, name: str, affiliation: list[str] | None = None):
        """
        Constructs an `Author` with the specified name and (optional)
        affiliations.
        """
        self.name = name
        self.affiliation = affiliation or []

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        if self.affiliation:
            return "{}({}, affiliation={})".format(
                _classname(self), repr(self.name), repr(self.affiliation)
            )
        return "{}({})".format(_classname(self), repr(self.name))

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Author):
            return self.name == other.name
        return False

class Link:
    """
    A light inner class for representing a result's links.
    """

    href: str
    """The link's `href` attribute."""
    title: str | None
    """The link's title."""
    rel: str
    """The link's relationship to the `Result`."""
    content_type: str | None
    """The link's HTTP content type."""

    def __init__(
        self,
        href: str,
        title: str | None = None,
        rel: str = "",
        content_type: str | None = None,
    ):
        """
        Constructs a `Link` with the specified link metadata.
        """
        self.href = href
        self.title = title
        self.rel = rel
        self.content_type = content_type

    def __str__(self) -> str:
        return self.href

    def __repr__(self) -> str:
        return "{}({}, title={}, rel={}, content_type={})".format(
            _classname(self),
            repr(self.href),
            repr(self.title),
            repr(self.rel),
            repr(self.content_type),
        )

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Link):
            return self.href == other.href
        return False