"""The database index in a connection URL is kept, not dropped (#471)."""

from unittest.mock import MagicMock, patch

import pytest

from graphrag_sdk.core.connection import ConnectionConfig, FalkorDBConnection


class TestDatabaseInTheUrlPath:
    def test_a_database_index_is_kept(self):
        assert ConnectionConfig.from_url("redis://localhost:6379/2").database == 2

    def test_zero_is_the_default(self):
        assert ConnectionConfig.from_url("redis://localhost:6379/0").database == 0
        assert ConnectionConfig.from_url("redis://localhost:6379").database == 0
        assert ConnectionConfig.from_url("redis://localhost:6379/").database == 0

    def test_a_rediss_url_keeps_it_too(self):
        assert ConnectionConfig.from_url("rediss://localhost:6379/3").database == 3

    def test_a_path_that_is_not_an_index_is_refused(self):
        with pytest.raises(ValueError, match="Unsupported database in URL path"):
            ConnectionConfig.from_url("redis://localhost:6379/knowledge_graph")

    def test_a_keyword_still_wins(self):
        assert ConnectionConfig.from_url("redis://localhost:6379/2", database=5).database == 5

    def test_the_pool_connects_to_that_database(self):
        # The config is only useful if it reaches the pool the driver uses.
        conn = FalkorDBConnection(ConnectionConfig.from_url("redis://localhost:6379/4"))
        with (
            patch("redis.asyncio.BlockingConnectionPool") as mock_pool,
            patch("falkordb.asyncio.FalkorDB") as mock_falkor,
        ):
            mock_falkor.return_value.select_graph = MagicMock()
            conn._ensure_client()
            assert mock_pool.call_args.kwargs["db"] == 4
