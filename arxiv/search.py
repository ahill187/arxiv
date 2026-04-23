from __future__ import annotations

import logging
import time
import math
from typing import TYPE_CHECKING

from arxiv.utils import SortCriterion, SortOrder, _classname

if TYPE_CHECKING:
    from typing_extensions import TypedDict
    import feedparser

    class FeedParserDict(TypedDict, total=False):
        id: str
        title: str
        summary: str
        authors: list[dict[str, str]]
        links: list[dict[str, str]]
        tags: list[dict[str, str]]
        updated_parsed: time.struct_time
        published_parsed: time.struct_time
        arxiv_comment: str
        arxiv_journal_ref: str
        arxiv_doi: str
        arxiv_primary_category: dict[str, str]

logger = logging.getLogger(__name__)


class Search:
    """
    A specification for a search of arXiv's database.

    To run a search, use `Search.run` to use a default client or `Client.run`
    with a specific client.
    """

    query: str
    """
    A query string.

    This should be unencoded. Use `au:del_maestro AND ti:checkerboard`, not
    `au:del_maestro+AND+ti:checkerboard`.

    See [the arXiv API User's Manual: Details of Query
    Construction](https://arxiv.org/help/api/user-manual#query_details).
    """
    id_list: list[str]
    """
    A list of arXiv article IDs to which to limit the search.

    See [the arXiv API User's
    Manual](https://arxiv.org/help/api/user-manual#search_query_and_id_list)
    for documentation of the interaction between `query` and `id_list`.
    """
    max_results: int | None
    """
    The maximum number of results to be returned in an execution of this
    search. To fetch every result available, set `max_results=None`.

    The API's limit is 300,000 results per query.
    """
    sort_by: SortCriterion
    """The sort criterion for results."""
    sort_order: SortOrder
    """The sort order for results."""

    def __init__(
        self,
        query: str = "",
        id_list: list[str] | None = None,
        max_results: int | None = 100,
        sort_by: SortCriterion = SortCriterion.Relevance,
        sort_order: SortOrder = SortOrder.Descending
    ):
        """
        Constructs an arXiv API search with the specified criteria.
        """
        self.query = query
        self.id_list = id_list or []
        # Handle deprecated v1 default behavior.
        self.max_results = None if max_results == math.inf else max_results
        self.sort_by = sort_by
        self.sort_order = sort_order

    def __str__(self) -> str:
        if self.query and self.id_list:
            return f"Search(query='{self.query}', id_list={len(self.id_list)} items)"
        elif self.query:
            return f"Search(query='{self.query}')"
        elif self.id_list:
            return f"Search(id_list={len(self.id_list)} items)"
        else:
            return "Search(empty)"

    def __repr__(self) -> str:
        return ("{}(query={}, id_list={}, max_results={}, sort_by={}, sort_order={}").format(
            _classname(self),
            repr(self.query),
            repr(self.id_list),
            repr(self.max_results),
            repr(self.sort_by),
            repr(self.sort_order),
        )

    def _url_args(self) -> dict[str, str]:
        """
        Returns a dict of search parameters that should be included in an API
        request for this search.
        """
        return {
            "search_query": self.query,
            "id_list": ",".join(self.id_list),
            "sortBy": self.sort_by.value,
            "sortOrder": self.sort_order.value,
        }
