# PDFDesk — Guido Cauli <guido.cauli@gmail.com>
# Pacchetto RPM dall'albero già preparato da make_pkgs.sh (macro pkgroot).
# L'eseguibile è autonomo (PyInstaller): le dipendenze automatiche sono disattivate e quelle reali sono elencate
# come librerie (nomi validi su RHEL/AlmaLinux/Rocky, Fedora e openSUSE).
%global debug_package %{nil}
%global __strip /bin/true
%global __brp_strip /bin/true
%global __os_install_post %{nil}

Name:           pdfdesk
Version:        @VERSION@
Release:        1
Summary:        Editor di PDF: modifica, firma, oscura, converte
License:        AGPL-3.0-or-later
URL:            https://github.com/guidocauli/pdfdesk
Packager:       @PACKAGER@
ExclusiveArch:  x86_64
AutoReqProv:    no
Requires:       glibc >= 2.34, (tzdata or timezone), ca-certificates
Requires:       libGL.so.1()(64bit), libEGL.so.1()(64bit), libfontconfig.so.1()(64bit), libfreetype.so.6()(64bit)
Requires:       libdbus-1.so.3()(64bit), libxkbcommon.so.0()(64bit), libxkbcommon-x11.so.0()(64bit)
Requires:       libX11.so.6()(64bit), libX11-xcb.so.1()(64bit), libxcb.so.1()(64bit), libxcb-cursor.so.0()(64bit)
Requires:       libxcb-icccm.so.4()(64bit), libxcb-image.so.0()(64bit), libxcb-keysyms.so.1()(64bit)
Requires:       libxcb-render-util.so.0()(64bit)
Requires:       libwayland-client.so.0()(64bit), libwayland-cursor.so.0()(64bit), libwayland-egl.so.1()(64bit)
Recommends:     opensc

%description
PDFDesk modifica testo e immagini dei PDF, unisce e divide file, firma con
certificati e smart card, oscura informazioni, converte in PDF/A e PDF/X,
riconosce il testo (OCR) e traduce i documenti.
Il programma è fornito «così com'è», senza alcuna garanzia (AGPL-3.0, sezioni 15 e 16).

%install
cp -a %{pkgroot}/. %{buildroot}/

%post
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database -q /usr/share/applications || :
command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || :

%postun
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database -q /usr/share/applications || :
command -v gtk-update-icon-cache >/dev/null 2>&1 && gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || :

%files
%dir /opt/pdfdesk
/opt/pdfdesk/pdfdesk
%license /opt/pdfdesk/LICENSE
%doc /opt/pdfdesk/README.md
%doc /opt/pdfdesk/THIRD_PARTY.md
/usr/bin/pdfdesk
/usr/share/applications/pdfdesk.desktop
/usr/share/icons/hicolor/*/apps/pdfdesk.*
%doc /usr/share/doc/pdfdesk/copyright
