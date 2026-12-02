# Ambiente di compilazione Linux di PDFDesk: AlmaLinux 9 (glibc 2.34).
# Un eseguibile compilato qui parte su ogni distribuzione con glibc >= 2.34: Ubuntu 22.04+, Linux Mint 21+,
# Debian 12+, RHEL/AlmaLinux/Rocky 9+, Fedora 35+, openSUSE Leap 15.6/Tumbleweed, Arch.
# (PySide6 6.12 richiede comunque glibc >= 2.34: non si può scendere sotto.)
# Python 3.11.18 e Ghostscript 10.02.1 si compilano dai sorgenti (le stesse versioni di Windows e macOS); di Ghostscript
# si copiano anche Resource e iccprofiles, che PDFDesk include nel pacchetto per PDF/A e PDF/X;
# i sorgenti, verificati con le somme qui sotto, vanno messi in packaging/linux/el9/src/ (vedi build_linux.sh).
FROM almalinux:9

# certificati aggiuntivi facoltativi (proxy aziendali che ispezionano HTTPS): file .crt in packaging/linux/el9/ca/
COPY ca/ /etc/pki/ca-trust/source/anchors/
RUN update-ca-trust

RUN dnf -y install dnf-plugins-core epel-release && dnf config-manager --set-enabled crb && \
    dnf -y install gcc gcc-c++ make binutils file which findutils tar gzip xz patchelf rpm-build \
        openssl-devel bzip2-devel libffi-devel zlib-devel xz-devel sqlite-devel readline-devel ncurses-devel \
        gdbm-devel libuuid-devel expat-devel \
        fontconfig freetype dbus-libs cups-libs libX11 libX11-xcb libXext libXrender libXi libSM libICE \
        libxcb xcb-util xcb-util-cursor xcb-util-image xcb-util-keysyms xcb-util-renderutil xcb-util-wm \
        libxkbcommon libxkbcommon-x11 libwayland-client libwayland-cursor libwayland-egl \
        mesa-libGL mesa-libEGL libglvnd-glx libglvnd-egl libdrm urw-base35-fonts dejavu-sans-fonts && \
    dnf clean all

# AlmaLinux 9 compila per x86-64-v2: Python e Ghostscript si compilano per l'x86-64 di base, così su un processore più
# vecchio parte almeno il controllo del processore (pdfdesk/cpucheck.py) e mostra un messaggio invece di un crash
ENV BASE_CFLAGS="-O2 -march=x86-64 -mtune=generic"
COPY src/Python-3.11.18.tgz src/ghostscript-10.02.1.tar.gz /tmp/src/
RUN cd /tmp/src && \
    echo "5f62711b12470fd435f83f1451c1b1ef4a179aebc715c716874b0967567d814e  Python-3.11.18.tgz" | sha256sum -c - && \
    echo "e429e4f5b01615a4f0f93a4128e8a1a4d932dff983b1774174c79c0630717ad9  ghostscript-10.02.1.tar.gz" | sha256sum -c - && \
    tar xzf Python-3.11.18.tgz && cd Python-3.11.18 && \
    ./configure --prefix=/opt/py311 --enable-shared --enable-optimizations --with-lto LDFLAGS="-Wl,-rpath,/opt/py311/lib" \
        CFLAGS="$BASE_CFLAGS" >/dev/null && \
    make -j"$(nproc)" >/dev/null 2>&1 && make altinstall >/dev/null && \
    cd /tmp/src && tar xzf ghostscript-10.02.1.tar.gz && cd ghostscript-10.02.1 && \
    ./configure --prefix=/usr/local --without-x --disable-cups --disable-gtk CFLAGS="$BASE_CFLAGS" >/dev/null && \
    make -j"$(nproc)" >/dev/null 2>&1 && make install >/dev/null && \
    cp -r Resource iccprofiles /usr/local/share/ghostscript/10.02.1/ && \
    rm -rf /tmp/src && /opt/py311/bin/python3.11 -V && gs --version && ls /usr/local/share/ghostscript/10.02.1/iccprofiles/srgb.icc

COPY requirements.lock /tmp/requirements.lock
ENV PIP_CERT=/etc/pki/tls/certs/ca-bundle.crt
RUN /opt/py311/bin/python3.11 -m pip install --no-cache-dir --no-deps -r /tmp/requirements.lock && rm /tmp/requirements.lock

ENV PYTHON=/opt/py311/bin/python3.11 QT_QPA_PLATFORM=offscreen LANG=C.UTF-8
WORKDIR /src
