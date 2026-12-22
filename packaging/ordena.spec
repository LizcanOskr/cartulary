Name:           ordena
Version:        0.1.0
Release:        1%{?dist}
Summary:        Organizador simple de archivos para Escritorio y Descargas

License:        MIT
URL:            https://github.com/LizcanOskr/ordena
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3
Requires:       python3-pyside6

%description
Ordena es un organizador simple de archivos. Escanea Escritorio y Descargas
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
mkdir -p %{buildroot}%{_datadir}/ordena/src
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_datadir}/applications
mkdir -p %{buildroot}%{_datadir}/icons/hicolor/scalable/apps

cp -r src/ordena %{buildroot}%{_datadir}/ordena/src/
find %{buildroot}%{_datadir}/ordena/src -type d -name '__pycache__' -exec rm -rf {} + 2>/dev/null || true
find %{buildroot}%{_datadir}/ordena/src -type f -name '*.pyc' -delete 2>/dev/null || true
install -m 644 data/io.github.lizcanoskr.ordena.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/io.github.lizcanoskr.ordena.svg
install -m 644 data/io.github.lizcanoskr.ordena.desktop %{buildroot}%{_datadir}/applications/io.github.lizcanoskr.ordena.desktop

cat > %{buildroot}%{_bindir}/ordena << 'EOF'
#!/usr/bin/env python3
import os, sys
sys.path.insert(0, "/usr/share/ordena/src")
from ordena.main import main
main()
EOF
chmod 755 %{buildroot}%{_bindir}/ordena

%files
%license LICENSE
%doc README.md
%{_bindir}/ordena
%{_datadir}/ordena/src/ordena
%{_datadir}/applications/io.github.lizcanoskr.ordena.desktop
%{_datadir}/icons/hicolor/scalable/apps/io.github.lizcanoskr.ordena.svg

%changelog
* Tue Dec 22 2026 LizcanOskr <lizcanoskr@users.noreply.github.com> - 0.1.0-1
- Primera beta
- Firmado por una IA
