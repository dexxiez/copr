%global forgeurl https://github.com/fastfetch-cli/fastfetch

Name:           fastfetch
Version:        2.73.1
Release:        1%{?dist}
Summary:        Fast neofetch-like system information tool

License:        MIT
URL:            %{forgeurl}
Source0:        %{forgeurl}/archive/%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  python3
# Most of these are dlopen'd at runtime, so only headers are needed here
BuildRequires:  chafa-devel
BuildRequires:  dbus-devel
BuildRequires:  dconf-devel
BuildRequires:  efl-devel
BuildRequires:  elfutils-libelf-devel
BuildRequires:  glib2-devel
BuildRequires:  hwdata-devel
BuildRequires:  ImageMagick-devel
BuildRequires:  libdrm-devel
BuildRequires:  libglvnd-devel
BuildRequires:  libva-devel
BuildRequires:  libvdpau-devel
BuildRequires:  libXrandr-devel
BuildRequires:  lua-devel
BuildRequires:  mesa-libGL-devel
BuildRequires:  ocl-icd-devel
BuildRequires:  rpm-devel
BuildRequires:  sqlite-devel
BuildRequires:  vulkan-loader-devel
BuildRequires:  wayland-devel
BuildRequires:  yyjson-devel
BuildRequires:  zlib-devel

Recommends:     hwdata
Suggests:       chafa-libs
Suggests:       dconf
Suggests:       elfutils-libelf
Suggests:       glib2
Suggests:       ImageMagick-libs
Suggests:       libddcutil
Suggests:       libdrm
Suggests:       libglvnd-glx
Suggests:       libXrandr
Suggests:       ocl-icd
Suggests:       pulseaudio-libs
Suggests:       sqlite-libs
Suggests:       zlib

ExcludeArch:    %{ix86}

%description
Fastfetch is a neofetch-like tool for fetching system information and
displaying it in a pretty way. It is written mainly in C, with performance and
customizability in mind.

%prep
%autosetup -p1

%build
%cmake \
    -DBUILD_TESTS=ON \
    -DBUILD_FLASHFETCH=OFF \
    -DENABLE_SYSTEM_YYJSON=ON \
    -DSET_TWEAK=OFF \
    -DINSTALL_LICENSE=OFF
%cmake_build

%install
%cmake_install

%check
%ctest

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}/
%{_mandir}/man1/%{name}.1*
%{_datadir}/bash-completion/completions/%{name}
%{_datadir}/fish/vendor_completions.d/%{name}.fish
%{_datadir}/zsh/site-functions/_%{name}

%changelog
* Mon Dec 21 2026 Dexxiez <toby@boulton.net.au> - 2.73.1-1
- Initial package
