This application lets an user play a track and records the stats based on the activity. For now, this application uses an in memory cache for frequently happening events, and there's a cronjob which keeps processing these events separately.

The application works on following models

- SiteUser: The user of this application
- Artist: Artist of the track
- Track: the base element of the application is track which is played by users.
- ArtistDailyStat: Daily statistics of artist data, it basically stores an aggregated count of all the tracks where this artist is part of.

Some things in this application follows eventual consistency instead of instanteneous updates as they're very frequent. These are handled by an inmemorycache, following is the flow how it's managed eventually:

1. When the actual event happens, it updates the inmemorycache
2. A cronjob runs for that task at a defined schedule.
3. The cronjob offloads all the events from the cache and updates the DB in bulk, and clears the cache. Any update in the cache is thread safe as `defaultdict` handles threads automatically.

There is an acceptable margin of error in this application mentioned while computing these details.

---

The daily artist stats update cron is yet to be implemented. Unlike other two crons which runs every 5 minutes, this cron will run every day. During the track play count update cron where it offloads the track play count cache and updates the database, the artists track count should be updated in the cache. Following is how it should happen. Let's take this example.

Suppose we have 3 tracks, t1, t2, t3. ("t" prefix used for tracks, "a" prefix for artists).

t1 has artists a1, a2.
t2 has artists a2, a3, a4.
t3 has artists a1, a4.

While aggregating the tracks cache, we see t1 has 30 listens, t2 has 55 listens, t3 has 90 listens. Following is how the artists track count will affect. Let's break it down in a reverse way (artist to track mapping).
a1 -> t1, t3
a2 -> t1, t2
a3 -> t2
a4 -> t2, t3

a1 listen count will be increased by 30+90 = 120.
a2 listen count will be increased by 30+55 = 85.
a3 listen count will be increased by 55.
a4 listen count will be increased by 55+90 = 145.

In the data insertion strategy for artists stats creation, following should be followed:

- Track listen count job runs every 5 minutes, in this job itself, the artist listen count cache should get updated
- Artist stats job will run every day at around midnight, and the counts should be updated during that time.
- While the artist job starts, the date should be stored and used to create ArtistStats object as the job might take more than one minute to run and using date in runtime might give the next date which will be incorrect.
- This job will create new objects in db everytime as it runs everyday once to aggregate all artists data.

It is guranted that the `aggregate_artist_daily_stats_cache` cron will start at exactly 23:59 and there won't be any cron blocking it at that timestamp.

---

We can assume that the inmemory cache of the server is completely failsafe for the simplicity of this use case. Later we might consider moving this to a distributed cache.
