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
snap 1home
tab 30; snap 2kundli
adb shell input swipe $((W/2)) $((H*75/100)) $((W/2)) $((H*30/100)) 600; sleep 2; snap 3kundli
tab 50; snap 4book
tab 70; snap 5classes
tab 90; snap 6offers
adb shell input keyevent 4; sleep 2; snap 7back
tab 50; adb shell input tap $((W*17/100)) $((H*37/100)); sleep 1; adb shell input tap $((W*22/100)) $((H*52/100)); sleep 1; adb shell input text Lakshmi; sleep 2; snap 8keyboard
adb logcat -d | grep -E "FATAL|AndroidRuntime|chromium.*(CONSOLE|Refused)|Capacitor/Console" | head -40 >> shots/log.txt
adb shell pidof com.astrologywithabindra.app >> shots/log.txt
true
