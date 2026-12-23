#!/bin/sh
# shot.sh url out w h
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files ${BG---default-background-color=00000000} --virtual-time-budget=12000 --force-device-scale-factor=${5:-1} --window-size=$3,$4 --screenshot="$2" "$1" 2>&1 | grep -v ERROR
