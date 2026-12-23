import unittest
from unittest.mock import patch

from ImdbDataExtraction.trending_downloader import trending_trailers


def response(*ids):
    titles = [{"latestTrailer": {"id": value} if value else None} for value in ids]
    return {"data": {"trendingTitles": {"titles": titles}}}


@patch.object(trending_trailers, "get_trending_trailers")
class TrendingTrailerTests(unittest.TestCase):
    def test_skips_missing_trailers_and_caps_ranked_results(self, fetch):
        fetch.side_effect = [response(None), response(None, "vi1", "vi2")]
        trailers = trending_trailers.fetch_ranked_trailers(1)
        self.assertEqual([t["trailer_id"] for t in trailers], ["vi1"])
        self.assertGreater(fetch.call_args.args[0], 1)

    def test_complete_results_need_one_request(self, fetch):
        fetch.return_value = response("vi1")
        self.assertEqual(len(trending_trailers.fetch_ranked_trailers(1)), 1)
        fetch.assert_called_once_with(1)

    def test_preserves_partial_results_if_retry_fails(self, fetch):
        fetch.side_effect = [response(None, "vi1"), None]
        trailers = trending_trailers.fetch_ranked_trailers(2)
        self.assertEqual([t["trailer_id"] for t in trailers], ["vi1"])
