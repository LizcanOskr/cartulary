Name:           cartulary
Version:        0.1.0
Release:        1%{?dist}
Summary:        Organizador simple de archivos para Escritorio y Descargas

License:        MIT
URL:            https://github.com/LizcanOskr/cartulary
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3
Requires:       python3-pyside6

%description
Cartulary es un organizador simple de archivos. Escanea Escritorio y Descargas
(solo lectura) y, cuando el usuario lo pide, mueve archivos con al menos 7 días
de antigüedad a las carpetas de destino configuradas (por ejemplo Google Drive
montado como disco). Los archivos sin categoría se resuelven preguntando al
usuario.

Firmado por una IA.

%prep
%setup -q

%build
# No build step (pure Python)

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{_datadir}/cartulary/src
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_datadir}/applications
mkdir -p %{buildroot}%{_datadir}/icons/hicolor/scalable/apps

cp -r src/cartulary %{buildroot}%{_datadir}/cartulary/src/
find %{buildroot}%{_datadir}/cartulary/src -type d -name '__pycache__' -exec rm -rf {} + 2>/dev/null || true
find %{buildroot}%{_datadir}/cartulary/src -type f -name '*.pyc' -delete 2>/dev/null || true
install -m 644 data/io.github.lizcanoskr.cartulary.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/io.github.lizcanoskr.cartulary.svg
install -m 644 data/io.github.lizcanoskr.cartulary.desktop %{buildroot}%{_datadir}/applications/io.github.lizcanoskr.cartulary.desktop

cat > %{buildroot}%{_bindir}/cartulary << 'EOF'
#!/usr/bin/env python3
import os, sys
sys.path.insert(0, "/usr/share/cartulary/src")
from cartulary.main import main
main()
EOF
chmod 755 %{buildroot}%{_bindir}/cartulary

%files
%license LICENSE
%doc README.md
%{_bindir}/cartulary
%{_datadir}/cartulary/src/cartulary
%{_datadir}/applications/io.github.lizcanoskr.cartulary.desktop
%{_datadir}/icons/hicolor/scalable/apps/io.github.lizcanoskr.cartulary.svg

%changelog
* Tue Dec 22 2026 LizcanOskr <lizcanoskr@users.noreply.github.com> - 0.1.0-1
- Primera beta
- Firmado por una IA
