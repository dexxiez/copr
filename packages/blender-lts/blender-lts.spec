%global blender_api 5.2
%global prefix %{_libdir}/%{name}

# Debuginfo for Blender runs to several GB. Not worth it for a personal repo.
%global debug_package %{nil}

# Only Blender itself loads the glTF bridge libraries in here.
%global __provides_exclude_from ^%{prefix}/.*$

Name:           blender-lts
Version:        5.2.6
Release:        3%{?dist}
Summary:        3D modeling, animation, rendering and post-production (LTS series)

# Blender is GPL-2.0-or-later (GPL-3.0-or-later as a whole); Cycles is
# Apache-2.0, OSL shaders BSD, Bullet Zlib.
License:        GPL-3.0-or-later AND GPL-2.0-or-later AND Apache-2.0 AND BSD-3-Clause AND Zlib
URL:            https://www.blender.org
Source0:        https://download.blender.org/source/blender-%{version}.tar.xz
# Upstream's own build of the same release, used only for its prebuilt Cycles
# CUDA kernels. Compiling those needs NVIDIA's nvcc, which COPR doesn't have.
Source1:        https://download.blender.org/release/Blender%{blender_api}/blender-%{version}-linux-x64.tar.xz

# The build setup and patches are derived from Fedora's own blender package:
# https://src.fedoraproject.org/rpms/blender (f44 branch, which is on 5.2)
#
# FFmpeg 9 (F45) support, from upstream main:
# https://github.com/blender/blender/commit/e3c92c22817dc0310a460c22f6b1e8e397517e3b
Patch0:         blender-ffmpeg9.patch
# Build against HIPRT 3; Blender 5.2 targets HIPRT 2.
Patch1:         blender-hiprt-log-level-upstream.patch
# Work around a SPIRV-Tools optimizer crash at startup (rhbz#2560332).
Patch2:         blender-vulkan-disable-shaderc-optimization.patch
# oneTBB 2023 (F45) needs const sort comparators, from upstream main:
# https://github.com/blender/blender/commit/af82c3ca2d0f94978bc8b4178c623fbed9767068
Patch3:         blender-onetbb-const-comparator.patch

# HIP kernels, OSL, OIDN and path guiding are x86_64-only in Fedora.
ExclusiveArch:  x86_64

BuildRequires:  cmake >= 3.21
BuildRequires:  ninja-build
BuildRequires:  gcc-c++ >= 14
BuildRequires:  mold
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

# Python
BuildRequires:  python3-devel
BuildRequires:  python3dist(numpy)
BuildRequires:  python3dist(requests)
BuildRequires:  python3dist(zstandard)
BuildRequires:  python3dist(cattrs)

# Windowing, input and GPU APIs
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(epoxy) >= 1.5.10
BuildRequires:  pkgconfig(gl)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(shaderc)
BuildRequires:  pkgconfig(vulkan)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-cursor)
BuildRequires:  pkgconfig(wayland-egl)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(xfixes)
BuildRequires:  pkgconfig(xi)
BuildRequires:  pkgconfig(xrender)
BuildRequires:  pkgconfig(xt)
BuildRequires:  pkgconfig(xxf86vm)
BuildRequires:  pkgconfig(openxr)
BuildRequires:  openxr-libs
BuildRequires:  libspnav-devel

# General libraries
BuildRequires:  pkgconfig(blosc)
BuildRequires:  pkgconfig(eigen3)
BuildRequires:  pkgconfig(expat)
BuildRequires:  pkgconfig(fftw3)
BuildRequires:  pkgconfig(fmt)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(fribidi)
BuildRequires:  pkgconfig(gmp)
BuildRequires:  pkgconfig(harfbuzz)
BuildRequires:  pkgconfig(jemalloc)
BuildRequires:  pkgconfig(liblzma)
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(libzstd)
BuildRequires:  pkgconfig(lzo2)
BuildRequires:  pkgconfig(pugixml)
BuildRequires:  pkgconfig(tbb)
BuildRequires:  pkgconfig(zlib)
BuildRequires:  cmake(ceres)
BuildRequires:  glog-devel
BuildRequires:  flexiblas-devel
BuildRequires:  metis-devel
BuildRequires:  libharu-devel
BuildRequires:  potrace-devel

# Geometry, scene formats and rendering
BuildRequires:  cmake(Alembic)
BuildRequires:  cmake(draco)
BuildRequires:  draco-static
BuildRequires:  cmake(materialx)
BuildRequires:  materialx-data
BuildRequires:  python3-materialx
BuildRequires:  cmake(meshoptimizer)
BuildRequires:  pkgconfig(manifold)
BuildRequires:  polyclipping2-devel
BuildRequires:  embree-devel >= 4.0.0
BuildRequires:  cmake(OpenImageDenoise)
BuildRequires:  openpgl-devel
BuildRequires:  opensubdiv-devel >= 3.4.4
BuildRequires:  openvdb-devel
BuildRequires:  openvdb-nanovdb-devel
BuildRequires:  usd-devel
BuildRequires:  %{_bindir}/oslc
BuildRequires:  OpenImageIO-plugin-osl
BuildRequires:  openshadinglanguage-common-headers >= 1.13.4
BuildRequires:  pkgconfig(oslcomp) >= 1.13.4

# AMD GPU kernels for Cycles
BuildRequires:  hipcc
BuildRequires:  hiprt-devel
BuildRequires:  rocm-core
BuildRequires:  rocm-device-libs
BuildRequires:  rocm-hip-devel
BuildRequires:  rocm-runtime-devel

# Images and video
BuildRequires:  cmake(Imath)
BuildRequires:  cmake(OpenColorIO) >= 2.0.0
BuildRequires:  cmake(OpenEXR)
BuildRequires:  cmake(OpenImageIO)
BuildRequires:  ffmpeg-free-devel
BuildRequires:  pkgconfig(libavdevice)
BuildRequires:  pkgconfig(libheif)
BuildRequires:  pkgconfig(libjpeg)
BuildRequires:  pkgconfig(libopenjp2)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libtiff-4)
BuildRequires:  pkgconfig(libwebp)
BuildRequires:  pkgconfig(openjph)
BuildRequires:  pkgconfig(thorvg-1)

# Audio
# Not pkgconfig(jack): that resolves to PipeWire's copy, in a path FindJack misses.
BuildRequires:  jack-audio-connection-kit-devel
BuildRequires:  pkgconfig(libpipewire-0.3) >= 1.1.0
BuildRequires:  pkgconfig(libpulse)
BuildRequires:  pkgconfig(openal)
BuildRequires:  pkgconfig(rubberband)
BuildRequires:  pkgconfig(sndfile)

# Imported by bundled scripts, so invisible to the dependency generator.
Requires:       python3dist(numpy)
Requires:       python3dist(requests)
Requires:       python3dist(zstandard)
Requires:       python3dist(cattrs)
Requires:       hicolor-icon-theme
Requires:       shared-mime-info
# Cycles only offers HIPRT if it can load the unversioned libamdhip64.so.
Recommends:     (rocm-hip-devel%{?_isa} if rocm-hip%{?_isa})

Provides:       bundled(audaspace)
Provides:       bundled(bullet)
Provides:       bundled(gflags)

%description
Blender is the free and open source 3D creation suite. It supports the
entirety of the 3D pipeline: modeling, rigging, animation, simulation,
rendering, compositing, motion tracking and video editing.

This package follows the %{blender_api} long-term support series. It lives in a private
prefix and runs as "blender-lts", so it can be installed next to Fedora's
blender package whatever version that is on.

%prep
%autosetup -n blender-%{version} -p1

# Upstream's module misses Fedora's OpenJPEG; CMake finds it without.
rm -f build_files/cmake/Modules/FindOpenJPEG.cmake
%py3_shebang_fix .

# Own window class on X11 (Wayland has a CMake option), so desktops don't
# group our windows under Fedora's blender launcher.
sed -i '/define GHOST_X11_RES_/s/"Blender"/"%{name}"/' \
    intern/ghost/intern/GHOST_SystemX11.hh
grep -q 'RES_CLASS "%{name}"' intern/ghost/intern/GHOST_SystemX11.hh

%build
export HIP_PATH=$(hipconfig -p)
export HIP_CLANG_PATH=$(hipconfig -l)

# The prefix is private because Fedora's blender owns the same paths under
# /usr/share/blender/%%{blender_api} whenever it is on the same series (F44).
#
# STRICT_BUILD_OPTIONS fails the build on a missing library instead of quietly
# dropping the feature.
#
# CUDA needs nothing at build time: the driver is dlopen'd, and the kernels are
# upstream's prebuilt ones, added in %%install. OptiX stays off: even with
# prebuilt kernels, its host code needs NVIDIA's proprietary SDK headers.
#
# System gflags clashes with the copy Ceres imports, hence the bundled one.
%cmake -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=%{prefix} \
    -DCMAKE_INSTALL_LIBDIR=lib \
    -DCMAKE_SKIP_RPATH=ON \
    -DBUILD_SHARED_LIBS=OFF \
    -DPYTHON_VERSION=%{python3_version} \
    -DWITH_STRICT_BUILD_OPTIONS=ON \
    -DWITH_LIBS_PRECOMPILED=OFF \
    -DWITH_INSTALL_PORTABLE=OFF \
    -DWITH_PYTHON_INSTALL=OFF \
    -DWITH_COMPILER_CCACHE=OFF \
    -DWITH_LINKER_MOLD=ON \
    -DWITH_CPU_CHECK=OFF \
    -DWITH_DOC_MANPAGE=ON \
    -DWITH_BLENDER_THUMBNAILER=OFF \
    -DWITH_GHOST_WAYLAND_APP_ID=%{name} \
    -DWITH_SYSTEM_GFLAGS=OFF \
    -DWITH_SYSTEM_GLOG=ON \
    -DWITH_FRIBIDI=ON \
    -DWITH_HARFBUZZ=ON \
    -DWITH_CYCLES_DEVICE_CUDA=ON \
    -DWITH_CYCLES_CUDA_BINARIES=OFF \
    -DWITH_CYCLES_DEVICE_OPTIX=OFF \
    -DWITH_CYCLES_DEVICE_HIP=ON \
    -DWITH_CYCLES_DEVICE_HIPRT=ON \
    -DWITH_CYCLES_HIP_BINARIES=ON \
    -DWITH_CYCLES_DEVICE_ONEAPI=OFF \
    -DHIP_HIPCC_EXECUTABLE=%{_bindir}/hipcc \
    -DOSL_COMPILER=%{_bindir}/oslc \
    -DUSD_LIBRARY=%{_libdir}/libusd_ms.so \
    -DEMBREE_INCLUDE_DIR=%{_includedir} \
    -DXR_OPENXR_SDK_LOADER_LIBRARY=%{_libdir}/libopenxr_loader.so.1 \
    -D_ffmpeg_INCLUDE_DIR=$(pkg-config --variable=includedir libavformat) \
    -Wno-dev
%cmake_build

%install
%cmake_install

# Prebuilt CUDA kernels. They must come from the same Blender version as the
# source, since Cycles shares struct layouts with them. Without these, Cycles
# tries to run nvcc at render time, which fails on GCC newer than CUDA supports.
tar -xf %{SOURCE1} -C %{buildroot}%{prefix}/share/blender \
    --strip-components=1 --no-same-owner --wildcards \
    '*/addons_core/cycles/lib/kernel_sm_*.cubin.zst' \
    '*/addons_core/cycles/lib/kernel_compute_*.ptx.zst'

mkdir -p %{buildroot}%{_bindir}
ln -s ../%{_lib}/%{name}/bin/blender %{buildroot}%{_bindir}/%{name}

# Desktop integration goes to /usr/share under our own name. The metainfo is
# dropped: its ID is upstream's and would clash with Fedora's blender.
pushd %{buildroot}%{prefix}/share
install -Dpm0644 applications/blender.desktop \
    %{buildroot}%{_datadir}/applications/%{name}.desktop
install -Dpm0644 icons/hicolor/scalable/apps/blender.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg
install -Dpm0644 icons/hicolor/symbolic/apps/blender-symbolic.svg \
    %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps/%{name}-symbolic.svg
install -Dpm0644 man/man1/blender.1 %{buildroot}%{_mandir}/man1/%{name}.1
rm -rf applications icons man metainfo doc
popd
desktop-file-edit \
    --set-name='Blender LTS' \
    --set-icon=%{name} \
    --set-key=Exec --set-value='%{name} %%f' \
    --set-key=StartupWMClass --set-value=%{name} \
    %{buildroot}%{_datadir}/applications/%{name}.desktop

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{name}.desktop
# Smoke test: embedded Python starts, and Cycles renders a frame on the CPU.
export BLENDER_SYSTEM_RESOURCES=%{buildroot}%{prefix}/share/blender/%{blender_api}
export BLENDER_USER_RESOURCES=$(mktemp -d)
cat > smoke.py <<'EOF'
import bpy, os
assert bpy.app.version_string.startswith("%{version}"), bpy.app.version_string
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 1
scene.render.resolution_x = scene.render.resolution_y = 64
scene.render.filepath = os.path.abspath("smoke.png")
bpy.ops.render.render(write_still=True)
assert os.path.getsize("smoke.png") > 0
EOF
%{buildroot}%{_bindir}/%{name} --background --factory-startup -noaudio \
    --python-exit-code 1 --python smoke.py

%files
%license COPYING doc/license/*-license.txt release/text/copyright.txt
%doc release/text/readme.html
%{_bindir}/%{name}
%{prefix}/
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg
%{_datadir}/icons/hicolor/symbolic/apps/%{name}-symbolic.svg
%{_mandir}/man1/%{name}.1*

%changelog
* Sun Dec 20 2026 Dexxiez <toby@boulton.net.au> - 5.2.6-3
- Ship upstream's prebuilt CUDA kernels, so NVIDIA GPU rendering works without
  the CUDA toolkit

* Sat Dec 19 2026 Dexxiez <toby@boulton.net.au> - 5.2.6-2
- Fix build with oneTBB 2023 (F45)

* Sat Dec 19 2026 Dexxiez <toby@boulton.net.au> - 5.2.6-1
- Initial package, tracking the 5.2 LTS series alongside Fedora's blender
