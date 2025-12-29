from django.db import models
from django.forms import model_to_dict
from django.utils import timezone


class SerializableModel():

    def _to_json(self):
        return model_to_dict(self)


class SiteUser(models.Model, SerializableModel):
    name = models.CharField(max_length=64)
    email = models.EmailField(max_length=64)
    listen_count = models.BigIntegerField(default=0)

    def __str__(self):
        return self.name


class Artist(models.Model, SerializableModel):
    name = models.CharField(max_length=128)
    email = models.EmailField(max_length=256, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class Track(models.Model):
    name = models.CharField(max_length=256)
    release_date = models.DateField(default=timezone.now)
    artists = models.ManyToManyField(Artist,
                                     related_name='tracks')
    play_count = models.BigIntegerField(default=0)

    def __str__(self):
        return self.name

    def _to_json(self):
        return {
            'name': self.name,
            'release_date': self.release_date,
            'artists': [a.name for a in self.artists.all()],
            'play_count': self.play_count,
        }


class ArtistDailyStat(models.Model, SerializableModel):
    date = models.DateField(default=timezone.now, db_index=True)
    artist = models.ForeignKey(Artist,
                               on_delete=models.CASCADE,
                               related_name='daily_stats')
    count = models.BigIntegerField(default=0)

    def __str__(self):
        return f'{self.artist.name} - {self.date}'

    class Meta:
        unique_together = ('date', 'artist',)
