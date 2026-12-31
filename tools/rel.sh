#!/bin/bash
R=com.hiroj.wallpapers
mkdir -p shots
say() { echo "$(date +%T) $*" | tee -a shots/steps.txt; }
timeout 240 adb install -r app/build/outputs/apk/release/app-release.apk
timeout 30 adb shell wm size 720x1600; timeout 30 adb shell wm density 280
sleep 20; timeout 30 adb logcat -c
timeout 60 adb shell am start -n $R/.MainActivity
for i in 01 02 03 04 05 06 07 08; do sleep 5; timeout 60 adb exec-out screencap -p > shots/r$i.png; say "r$i $(stat -c %s shots/r$i.png)"; done
timeout 60 adb shell am start -n $R/.MainActivity --ei page 3; sleep 8; timeout 60 adb exec-out screencap -p > shots/browse.png; say browse
timeout 60 adb shell am start -n $R/.MainActivity --ei page 2; sleep 8; timeout 60 adb exec-out screencap -p > shots/settings.png; say settings
timeout 60 adb shell am start -a android.service.wallpaper.CHANGE_LIVE_WALLPAPER --ecn android.service.wallpaper.extra.LIVE_WALLPAPER_COMPONENT $R/.HirojWallpaper; sleep 15; timeout 60 adb exec-out screencap -p > shots/picker.png; say picker
timeout 40 adb shell uiautomator dump /sdcard/u.xml; timeout 20 adb exec-out cat /sdcard/u.xml > shots/picker.xml
timeout 30 adb logcat -d > shots/full.txt; timeout 30 adb logcat -d -b crash > shots/crash.txt
timeout 30 adb shell "top -H -n 1 -b | head -40" > shots/top.txt
timeout 60 adb root; sleep 5; timeout 60 adb shell "cat /data/anr/* | head -400" > shots/anr.txt
say "alive $(timeout 20 adb shell pidof $R)"; exit 0
