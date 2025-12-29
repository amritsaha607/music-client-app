from collections import defaultdict
from copy import copy


class Cache:

    def __init__(self, _type: type):
        self.data = defaultdict(_type)

    def _increment(self, key):
        if self.data.default_factory != int:
            raise ValueError("This cache doesn't store integer type values")

        self.data[key] += 1

    def _add(self, key, val):
        if self.data.default_factory != int:
            raise ValueError("This cache doesn't store integer type values")

        self.data[key] += val

    def offload(self):
        """
        There might be a slight mismatch of number here.
        We're first copying the data into result, and then clearing the data.
        In between these two operations, there is a possibility that few increments might have come.
        This much error is acceptable and can be considered as an acceptable error margin for this app.
        """
        result = copy(self.data)
        self.data.clear()
        return result


class MusicClientCacheManager:

    def __init__(self):
        self.user_listen_count_cache = Cache(int)
        self.track_play_count_cache = Cache(int)
        self.artist_daily_stats_count_cache = Cache(int)

    def _listen_to_track(self, track_id, user_id):
        self.user_listen_count_cache._increment(user_id)
        self.track_play_count_cache._increment(track_id)

    def _update_artist_stats_count(self, artist_id, _count: int):
        self.artist_daily_stats_count_cache._add(artist_id, _count)


cache_manager = MusicClientCacheManager()
