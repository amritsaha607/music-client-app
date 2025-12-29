import json

from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from utils.decorators import handle_exception

from .cache.manager import cache_manager
from .cronjobs import (aggregate_artist_daily_stats_cache,
                       aggregate_track_play_count_cache,
                       aggregate_user_listen_count_cache)
from .db_query import get_artist_by_id, get_track_by_id

RESPONSE_OK = {
    'message': 'ok',
}


@method_decorator([csrf_exempt, handle_exception],
                  name='dispatch')
class ArtistsView(View):

    def get(self, request):
        artist_id = request.GET.get('artistId')
        artist = get_artist_by_id(artist_id)
        return JsonResponse(artist._to_json())


@method_decorator([csrf_exempt, handle_exception],
                  name='dispatch')
class ListenToTrackView(View):

    def post(self, request):
        """
        This API doesn't need validation of trackid and userid as this is handled by it's upstream service.
        """
        data = json.loads(request.body)
        track_id = data.get('trackId')
        user_id = data.get('userId')

        cache_manager._listen_to_track(track_id, user_id)

        return JsonResponse(RESPONSE_OK)
