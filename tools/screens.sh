#!/bin/bash
# Called by the Screenshots workflow with an emulator running.
A=com.hiroj.wallpapers.debug
M=$A/com.hiroj.wallpapers.MainActivity
mkdir -p shots
adb install -r app/build/outputs/apk/debug/app-debug.apk || exit 1
adb logcat -c
snap() { adb exec-out screencap -p > "shots/$1.png"; }
adb shell am start -W -n $M; sleep 14; snap ui_home
adb shell input swipe 900 1000 150 1000 180; sleep 6; snap ui_next
adb shell am start -n $M --ei page 3; sleep 9; snap ui_browse
adb shell input swipe 540 1700 540 500 400; sleep 5; snap ui_browse2
adb shell am start -n $M --ei page 1; sleep 6; snap ui_create
adb shell am start -n $M --ei page 2; sleep 6; snap ui_settings
adb shell input swipe 540 1800 540 500 400; sleep 4; snap ui_settings2
# Every design on every scene, drawn by the app itself.
adb shell am broadcast -n $A/com.hiroj.wallpapers.Shots
for i in $(seq 1 90); do sleep 10; adb logcat -d -s Hiroj:I | grep -q "shots done" && break; done
adb pull "/sdcard/Android/data/$A/files/shots" shots/walls || true
adb logcat -d -b crash > shots/crash.txt
adb logcat -d -s Hiroj:V AndroidRuntime:E > shots/log.txt
adb shell pidof $A > shots/alive.txt
exit 0
