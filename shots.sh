mkdir -p shots
adb shell settings put global window_animation_scale 0
adb install astrology-with-abindra.apk > shots/log.txt 2>&1
adb logcat -c
adb shell monkey -p com.astrologywithabindra.app -c android.intent.category.LAUNCHER 1 >/dev/null
sleep 25
S=$(adb shell wm size | grep -oE '[0-9]+x[0-9]+' | tail -1); W=${S%x*}; H=${S#*x}
echo "$S" >> shots/log.txt
snap(){ adb exec-out screencap -p > shots/$1.png; }
tab(){ adb shell input tap $((W*$1/100)) $((H*93/100)); sleep 3; }
snap 1update
adb shell input tap $((W*25/100)) $((H*15/100)); sleep 6; snap 2tap
adb shell dumpsys activity activities | grep -E "topResumedActivity|dat=" | head -5 >> shots/log.txt
adb shell am start -n com.astrologywithabindra.app/.MainActivity; sleep 3
tab 30; adb shell input tap $((W/2)) $((H*32/100)); sleep 2; adb shell input text mysore; sleep 2; snap 3place
adb logcat -d | grep -E "FATAL|AndroidRuntime|chromium.*(CONSOLE|Refused)|Capacitor/Console" | head -40 >> shots/log.txt
adb shell pidof com.astrologywithabindra.app >> shots/log.txt
true
