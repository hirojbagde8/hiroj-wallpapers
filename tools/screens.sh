#!/bin/bash
# Called by the Screenshots workflow with an emulator running.
A=com.hiroj.wallpapers.debug
M=$A/com.hiroj.wallpapers.MainActivity
mkdir -p shots
say() { echo "$(date +%T) $*" | tee -a shots/steps.txt; }
sh_() { timeout 60 adb shell "$@"; }
snap() { here; timeout 60 adb exec-out screencap -p > "shots/$1.png"; say "$1 $(stat -c %s shots/$1.png)"; }
timeout 240 adb install -r app/build/outputs/apk/debug/app-debug.apk || exit 1
say installed
# A smaller screen is less work for a processor that has to stand in for a graphics chip.
timeout 30 adb shell wm size 720x1600; timeout 30 adb shell wm density 280
here() { timeout 10 adb get-state >/dev/null 2>&1 || { say "the emulator is gone"; exit 0; }; }
timeout 30 adb logcat -c
sh_ settings put global hide_error_dialogs 1
sh_ am start -n $M; sleep 25; snap ui_home
sh_ input swipe 600 700 100 700 180; sleep 10; snap ui_next
sh_ am start -n $M --ei page 3; sleep 15; snap ui_browse
sh_ input swipe 360 1250 360 400 400; sleep 8; snap ui_browse2
sh_ am start -n $M --ei page 1; sleep 10; snap ui_create
sh_ am start -n $M --ei page 2; sleep 10; snap ui_settings
sh_ input swipe 360 1300 360 400 400; sleep 6; snap ui_settings2
# Uses the app as a person would: gives a heart, sets the wallpaper, lets it change by itself.
tap() {
  for n in 1 2 3; do
    timeout 40 adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1
    P=$(timeout 20 adb exec-out cat /sdcard/u.xml | python3 -c '
import re, sys
want, x = sys.argv[1].lower(), sys.stdin.read()
for t in re.findall(r"<node [^>]*>", x):
    a = dict(re.findall(r"([\w-]+)=\"([^\"]*)\"", t))
    if want in (a.get("text", "").lower(), a.get("content-desc", "").lower()):
        q = list(map(int, re.findall(r"\d+", a["bounds"]))); print((q[0] + q[2]) // 2, (q[1] + q[3]) // 2); break' "$1")
    [ -n "$P" ] && { say "tap $1 at $P"; sh_ input tap $P; return 0; }
    sleep 2
  done
  say "no $1"; return 1
}
prefs() { timeout 20 adb shell "run-as $A cat shared_prefs/hiroj.xml" 2>/dev/null; }
now() { prefs | grep -o 'name="look">[^<]*' | sed 's/&quot;/"/g' | grep -o '"id":"[^"]*"'; }
sh_ am start -n $M; sleep 4; sh_ input keyevent 4; sh_ am start -n $M; sleep 12
tap "Add to favourites"; sleep 2; snap use_heart; say "favourites: $(prefs | grep -o 'name="favs">[^<]*')"
tap "Use"; sleep 3; snap use_sheet
tap "Wallpaper only"; sleep 10; snap use_picker
tap "Set wallpaper"; sleep 4; snap use_where
tap "Home and lock screens" || tap "Home screen and lock screen" || tap "Home screen & lock screen"; sleep 8
sh_ input keyevent 3; sleep 8; snap use_home; say "in use: $(now)"
sh_ am start -n $M --ei page 2; sleep 8; sh_ input swipe 360 1300 360 400 400; sleep 4
tap "Every lock"; sleep 2; snap use_every; say "mode: $(prefs | grep -o 'name="fresh" value="[^"]*"')"
sh_ input keyevent 3
for i in 1 2 3; do sleep 4; sh_ input keyevent 223; sleep 6; sh_ input keyevent 224; sleep 2; sh_ wm dismiss-keyguard; sleep 7; say "after lock $i: $(now)"; snap use_after$i; done
sh_ am start -n $M; sleep 10

# Every design on the home screen, drawn by the app itself.
sh_ am broadcast -n $A/com.hiroj.wallpapers.Shots --ei scene 2
for i in $(seq 1 60); do
  sleep 12; here
  N=$(timeout 20 adb shell "ls /sdcard/Android/data/$A/files/shots 2>/dev/null | wc -l" | tr -d '\r')
  say "drawn $N"
  timeout 20 adb logcat -d -s Hiroj:I | grep -q "shots done" && break
done
timeout 240 adb pull "/sdcard/Android/data/$A/files/shots" shots/walls
timeout 30 adb logcat -d -b crash > shots/crash.txt
timeout 30 adb logcat -d -s Hiroj:V AndroidRuntime:E ActivityManager:E > shots/log.txt
sh_ pidof $A > shots/alive.txt
# The build people download is made smaller and faster by R8, so it gets a look of its own.
sh_ am force-stop $A
R=com.hiroj.wallpapers
timeout 240 adb install -r app/build/outputs/apk/release/app-release.apk | tail -1
timeout 30 adb logcat -c; timeout 30 adb logcat -b crash -c
sh_ am start -n $R/.MainActivity; sleep 22; snap release_home
sh_ am start -n $R/.MainActivity --ei page 3; sleep 10; snap release_browse
timeout 30 adb logcat -d -b crash > shots/release_crash.txt
say "release alive: $(sh_ pidof $R)"
say done
exit 0
