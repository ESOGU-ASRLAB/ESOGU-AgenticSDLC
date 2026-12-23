#!/bin/bash
# Starts the desktop, a loopback forward to the isolated dashboard, and the NOCA controllers.
export DISPLAY=:1 XAUTHORITY=$HOME/.Xauthority
rm -f /tmp/.X1-lock; touch "$XAUTHORITY"; xauth add :1 . "$(openssl rand -hex 16)"
Xvfb :1 -screen 0 1280x800x24 -auth "$XAUTHORITY" -nolisten tcp &
for i in $(seq 40); do xdpyinfo >/dev/null 2>&1 && break; sleep .25; done
eval "$(dbus-launch --sh-syntax)"; export DBUS_SESSION_BUS_ADDRESS
gsettings set org.gnome.desktop.interface toolkit-accessibility true
xfce4-session >/tmp/xfce.log 2>&1 &
# The dashboard only accepts Host 127.0.0.1:19101, so it must look local to the browser.
socat TCP-LISTEN:19101,bind=127.0.0.1,fork,reuseaddr TCP:relay:19101 &
sleep 3; cd /opt/noca; export NOCA_SERVICE_AUTH_PUBLIC_DOCS=false BROWSER_EXECUTABLE_PATH=/usr/bin/chromium
./run_executables.sh > /tmp/controllers.log 2>&1
echo "launcher exit $?"; tail -n 4 /tmp/controllers.log; sleep infinity
