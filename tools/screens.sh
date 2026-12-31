#!/bin/bash
# Called by the Screenshots workflow with an emulator running.
A=com.hiroj.wallpapers.debug
M=$A/com.hiroj.wallpapers.MainActivity
mkdir -p shots
say() { echo "$(date +%T) $*" | tee -a shots/steps.txt; }
sh_() { timeout 60 adb shell "$@"; }
snap() { timeout 60 adb exec-out screencap -p > "shots/$1.png"; say "$1 $(stat -c %s shots/$1.png)"; }
timeout 240 adb install -r app/build/outputs/apk/debug/app-debug.apk || exit 1
say installed
timeout 30 adb logcat -c
sh_ settings put global hide_error_dialogs 1
sh_ am start -n $M; sleep 25; snap ui_home
sh_ input swipe 900 1000 150 1000 180; sleep 10; snap ui_next
sh_ am start -n $M --ei page 3; sleep 15; snap ui_browse
sh_ input swipe 540 1700 540 500 400; sleep 8; snap ui_browse2
sh_ am start -n $M --ei page 1; sleep 10; snap ui_create
sh_ am start -n $M --ei page 2; sleep 10; snap ui_settings
sh_ input swipe 540 1800 540 500 400; sleep 6; snap ui_settings2
# Every design on the home screen, drawn by the app itself.
sh_ am broadcast -n $A/com.hiroj.wallpapers.Shots --ei scene 2
for i in $(seq 1 60); do
  sleep 12
  N=$(timeout 20 adb shell "ls /sdcard/Android/data/$A/files/shots 2>/dev/null | wc -l" | tr -d '\r')
  say "drawn $N"
  timeout 20 adb logcat -d -s Hiroj:I | grep -q "shots done" && break
done
timeout 240 adb pull "/sdcard/Android/data/$A/files/shots" shots/walls
timeout 30 adb logcat -d -b crash > shots/crash.txt
timeout 30 adb logcat -d -s Hiroj:V AndroidRuntime:E ActivityManager:E > shots/log.txt
sh_ pidof $A > shots/alive.txt
say done
exit 0
