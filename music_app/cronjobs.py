import schedule

from utils.decorators import timer

from .cache.manager import cache_manager
from .db_query import (_bulk_create, _bulk_update, get_track_by_id,
                       get_user_by_id)
from .models import SiteUser, Track

DB_OPERATIONS_BATCH_SIZE = 100


def _bulk_create_and_clear(model, data_list: list):
    objs = _bulk_create(model, data_list)
    data_list.clear()
    return objs


def _bulk_update_and_clear(model, data_list: list):
    objs = _bulk_update(model, data_list)
    data_list.clear()
    return objs


@timer
def aggregate_track_play_count_cache():
    track_count_mappings = cache_manager.track_play_count_cache.offload()

    runtime_tracks = []
    for track_id, play_count in track_count_mappings.items():
        track = get_track_by_id(track_id)
        track.play_count += play_count
        runtime_tracks.append(track)

        if len(runtime_tracks) == DB_OPERATIONS_BATCH_SIZE:
            tracks = _bulk_update_and_clear(Track, runtime_tracks)

    if len(runtime_tracks) > 0:
        tracks = _bulk_update_and_clear(Track, runtime_tracks)


@timer
def aggregate_user_listen_count_cache():
    user_listen_mappings = cache_manager.user_listen_count_cache.offload()

    runtime_users = []
    for user_id, listen_count in user_listen_mappings.items():
        user = get_user_by_id(user_id)
        user.listen_count += listen_count
        runtime_users.append(user)

        if len(runtime_users) == DB_OPERATIONS_BATCH_SIZE:
            _bulk_update_and_clear(SiteUser, runtime_users)

    if len(runtime_users) > 0:
        _bulk_update_and_clear(SiteUser, runtime_users)


@timer
def aggregate_artist_daily_stats_cache():
    pass


schedule.every(5).minutes.do(aggregate_track_play_count_cache)
schedule.every(5).minutes.do(aggregate_user_listen_count_cache)
schedule.every().day.at("23:59").do(aggregate_artist_daily_stats_cache)
