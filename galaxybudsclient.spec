%global debug_package %{nil}
%global __strip /bin/true

Name:           galaxybudsclient
Version:        6.0.0
Release:        1%{?dist}
Summary:        Unofficial Galaxy Buds Manager for Linux

License:        GPL-3.0-only
URL:            https://github.com/timschneeb/GalaxyBudsClient
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz

BuildRequires:  dotnet-sdk-10.0

ExclusiveArch:  x86_64

%description
Configure and control any Samsung Galaxy Buds device and integrate them into
your desktop.

Aside from standard features known from the official Android app, this project
helps you to release the full potential of your earbuds and implements new
functionality such as:

- Detailed battery statistics
- Diagnostics and factory self-tests
- Loads of hidden debugging information
- Customizable long-press touch actions
- Firmware flashing, downgrading (Buds+, Buds Pro)
and much more...

%prep
%autosetup -n GalaxyBudsClient-%{version}

# Align global.json and TargetFramework with Fedora 45's .NET 10 SDK (10.0.115)
sed -i 's/"version": "11.0.100"/"version": "10.0.100"/' global.json
sed -i 's/"rollForward": "latestPatch"/"rollForward": "latestFeature"/' global.json

find . -maxdepth 3 -type f \( -name '*.csproj' -o -name '*.props' -o -name '*.targets' \) \
    -exec sed -i 's/>net11\.0</>net10.0</g; s/"net11\.0"/"net10.0"/g' {} +

# Downgrade EF Core 11.x package references to 10.0.0 for net10.0 compatibility
find . -maxdepth 3 -type f \( -name '*.csproj' -o -name '*.props' \) \
    -exec sed -i -E 's/(Microsoft\.EntityFrameworkCore\.[^"<>"]+["\x27][^>]*Version=["\x27])11\.[0-9]+\.[0-9]+(-[^"\x27]+)?/\110.0.0/g' {} +

%build
dotnet restore \
       -r linux-x64 \
       -p:TargetFramework=net10.0 \
       --configfile GalaxyBudsClient/nuget.config \
       GalaxyBudsClient/GalaxyBudsClient.csproj

dotnet publish \
       -r linux-x64 \
       -f net10.0 \
       -o bin_linux64 \
       -c Release \
       -p:PublishSingleFile=true \
       --self-contained true \
       --no-restore \
       GalaxyBudsClient/GalaxyBudsClient.csproj

%install
install -D -m 755 bin_linux64/GalaxyBudsClient %{buildroot}%{_bindir}/GalaxyBudsClient
install -D -m 644 GalaxyBudsClient/Resources/icon.png %{buildroot}%{_datadir}/icons/hicolor/144x144/apps/GalaxyBudsClient.png

mkdir -p %{buildroot}%{_datadir}/applications

cat > %{buildroot}%{_datadir}/applications/GalaxyBudsClient.desktop << EOF
[Desktop Entry]
Name=Galaxy Buds Manager
Exec=GalaxyBudsClient
Icon=/usr/share/icons/hicolor/144x144/apps/GalaxyBudsClient.png
Type=Application
Categories=Utility;
Keywords=samsung;galaxy;buds;headphone;bluetooth;
EOF

%files
%license LICENSE
%doc README.md
%{_bindir}/GalaxyBudsClient
%{_datadir}/icons/hicolor/144x144/apps/GalaxyBudsClient.png
%{_datadir}/applications/GalaxyBudsClient.desktop

%changelog
%autochangelog
