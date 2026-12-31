package com.hiroj.wallpapers;

import android.content.Context;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.Set;
import java.util.TimeZone;

/** Changes the wallpaper by itself: once a day, or every time the phone is locked. It happens while the screen is dark. */
final class Shuffle {
    static final int OFF = 0, DAY = 1, LOCK = 2;

    private static long day(long t) { return (t + TimeZone.getDefault().getOffset(t)) / 86_400_000L; }

    /** The screen has just gone dark. The wallpaper and always-on both ask; the second question finds the work done. */
    static void dark(Context c) {
        int m = P.i(P.FRESH, OFF);
        if (m == OFF || !HirojWallpaper.active(c)) return;
        long now = System.currentTimeMillis(), was = P.sp.getLong(P.FRESH_AT, 0);
        if (m == DAY ? day(now) == day(was) : Math.abs(now - was) < 3000) return;
        Look l = pick();
        if (l == null) return;
        P.sp.edit().putString(P.LOOK, l.json()).putLong(P.FRESH_AT, now).apply();
        HirojWallpaper.changed();
    }

    /** Counting starts now, so switching it on does not take away the wallpaper just chosen. */
    static void mode(int m) { P.sp.edit().putInt(P.FRESH, m).putLong(P.FRESH_AT, System.currentTimeMillis()).apply(); }

    /** One of the favourites, or of all while there are fewer than two; never the one in use. */
    static Look pick() {
        Set<String> f = Catalog.favs();
        String used = P.look().id;
        List<Look> hearts = new ArrayList<>(), rest = new ArrayList<>();
        int liked = 0;
        for (Catalog.Item i : Catalog.all()) {
            boolean h = f.contains(i.look.id);
            if (h) liked++;
            if (i.look.id.equals(used)) continue;
            rest.add(i.look);
            if (h) hearts.add(i.look);
        }
        List<Look> from = liked >= 2 ? hearts : rest;
        if (from.isEmpty()) return null;
        Look l = from.get(new Random().nextInt(from.size())).copy();
        l.live = P.b("live_" + l.id, true);
        return l;
    }
}
