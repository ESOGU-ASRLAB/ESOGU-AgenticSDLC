# Disposable X11/Xfce desktop target for the signed NOCA controllers (documented standalone deployment).
FROM debian:trixie-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    xvfb xfce4-session xfwm4 xfdesktop4 xfce4-panel xfce4-terminal xauth chromium scrot curl lsof x11-utils \
    x11-xserver-utils dbus dbus-x11 xterm wmctrl xdotool python3 python3-gi gir1.2-atspi-2.0 at-spi2-core \
    libnss3 libatk-bridge2.0-0 libgbm1 libasound2t64 libgtk-3-0 procps openssl socat fonts-dejavu-core \
    fonts-noto-core ca-certificates libglib2.0-bin gsettings-desktop-schemas \
 && rm -rf /var/lib/apt/lists/* && useradd -m -u 1000 -s /bin/bash desk
COPY --chown=desk:desk controllers/ /opt/noca/
COPY --chmod=755 entry.sh /entry.sh
USER desk
WORKDIR /home/desk
CMD ["/entry.sh"]
