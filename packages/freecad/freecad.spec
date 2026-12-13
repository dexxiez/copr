%global forgeurl https://github.com/FreeCAD/FreeCAD

# Debuginfo for FreeCAD plus its bundled Coin/SMESH runs to several GB and
# roughly doubles the build time on COPR. Not worth it for a personal repo.
%global debug_package %{nil}

# Everything lives under a private prefix; the binaries find lib/ via RUNPATH.
# lib/ must keep its Provides: the dependency generator emits Requires on
# libFreeCADApp.so, libSMESH.so etc., and only these files can satisfy them.
# Filtering by name instead would need a hand-kept list that breaks whenever
# an auto-bump adds a library. The Python extension modules in Mod/ and Ext/
# are never linked against, so keep those out of the Provides namespace.
%global __provides_exclude_from ^%{_libdir}/%{name}/(Mod|Ext)/.*$

Name:           freecad
# Fedora ships freecad with Epoch 1; without matching it, Fedora's 1:1.1.x
# would always win over this repo's 0:26.x on upgrade.
Epoch:          1
Version:        26.3
Release:        2%{?dist}
Summary:        General purpose parametric 3D CAD modeler

# FreeCAD itself is LGPL; the bundled third-party pieces add the rest.
License:        LGPL-2.0-or-later AND BSD-3-Clause AND ISC AND MIT AND BSL-1.0 AND LGPL-2.1-or-later
URL:            https://www.freecad.org
# The release asset, not the archive/ tarball: it includes the git submodules
# (Coin, pivy, OndselSolver, GSL, AddonManager) which archive/ omits. It also
# has no top-level directory, hence the -c in %%prep.
Source0:        %{forgeurl}/releases/download/%{version}/freecad_source_%{version}.tar.gz

# Upstream only builds and tests 64-bit little-endian Linux.
ExclusiveArch:  x86_64 aarch64

BuildRequires:  cmake >= 3.22
BuildRequires:  ninja-build
BuildRequires:  gcc-c++
BuildRequires:  gcc-gfortran
BuildRequires:  swig
BuildRequires:  doxygen
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

# Python side. FreeCAD needs >= 3.10 with no upper bound, so the system 3.14
# is fine; the version-sensitive part was pivy, which is now bundled below.
BuildRequires:  python3-devel
BuildRequires:  python3-pybind11
BuildRequires:  python3-pyside6-devel
BuildRequires:  python3-shiboken6-devel
BuildRequires:  pyside6-tools
BuildRequires:  python3-matplotlib
BuildRequires:  python3-lark
BuildRequires:  python3-pycxx-devel

# Qt 6
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtsvg-devel
BuildRequires:  qt6-qttools-devel
BuildRequires:  qt6-qttools-static

# Geometry / meshing / maths
BuildRequires:  opencascade-devel
BuildRequires:  vtk-devel
BuildRequires:  med-devel
BuildRequires:  hdf5-devel
BuildRequires:  eigen3-devel
BuildRequires:  boost-devel
BuildRequires:  tbb-devel
BuildRequires:  openmpi-devel

# Misc libraries
BuildRequires:  xerces-c-devel
BuildRequires:  yaml-cpp-devel
BuildRequires:  fmt-devel
BuildRequires:  libicu-devel
BuildRequires:  freeimage-devel
BuildRequires:  libspnav-devel
BuildRequires:  zlib-devel

# The bundled Coin3D build links these from the system.
BuildRequires:  expat-devel
BuildRequires:  freetype-devel
BuildRequires:  fontconfig-devel
BuildRequires:  libglvnd-devel
BuildRequires:  mesa-libGLU-devel
BuildRequires:  mesa-libEGL-devel
BuildRequires:  libXmu-devel
BuildRequires:  libXi-devel

# Runtime Python modules imported by workbenches but not linked against, so
# the dependency generator can't see them. Note python3-pivy is deliberately
# absent: the bundled copy in Mod/pivy is the one FreeCAD loads.
Requires:       python3-pyside6
Requires:       python3-matplotlib
Requires:       python3-collada
Requires:       python3-defusedxml
Requires:       python3-ply
Requires:       python3-typing-extensions
Requires:       python3-lark
Requires:       python3dist(pyyaml)
Requires:       qt6-assistant
# FEM meshing goes through Gmsh (netgen is disabled at build time, see below).
Recommends:     gmsh
Requires:       hicolor-icon-theme

# Fedora splits shared data into a noarch -data subpackage; this build keeps
# it in one package, so replace theirs to avoid file conflicts on upgrade.
Obsoletes:      %{name}-data < %{epoch}:%{version}-%{release}
Provides:       %{name}-data = %{epoch}:%{version}-%{release}

Provides:       bundled(coin3d)
Provides:       bundled(python3-pivy)
Provides:       bundled(smesh)
Provides:       bundled(OndselSolver)
Provides:       bundled(microsoft-gsl)

%description
FreeCAD is a general purpose feature-based, parametric 3D modeler for CAD,
MCAD, CAx, CAE and PLM, aimed directly at mechanical engineering and product
design but also fitting a wider range of uses in engineering, such as
architecture or other engineering specialties.

This build tracks upstream releases and uses FreeCAD's own bundled Coin3D and
pivy rather than the distribution's, so the 3D view and its Python bindings
always match what upstream tests against.

%prep
%autosetup -c -n %{name}-%{version} -p1

%build
# BUILD_FEM_NETGEN is off: netgen 6.2.2606 (F45) made netgen::Segment's
# members private, and the bundled SMESH NETGENPlugin no longer compiles
# against it. Fedora's own freecad builds the same way. FEM still meshes via
# Gmsh.
#
# Some modules over-link; keep only what is actually used.
export LDFLAGS="%{build_ldflags} -Wl,--as-needed"

# The prefix is private (%%{_libdir}/freecad) because FreeCAD expects bin/,
# lib/, Mod/ and Ext/ side by side. Shared data goes straight to /usr/share.
%cmake -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=%{_libdir}/%{name} \
    -DCMAKE_INSTALL_LIBDIR=lib \
    -DCMAKE_INSTALL_DATADIR=%{_datadir}/%{name} \
    -DCMAKE_INSTALL_DOCDIR=%{_docdir}/%{name} \
    -DCMAKE_INSTALL_INCLUDEDIR=%{_includedir} \
    -DRESOURCEDIR=%{_datadir}/%{name} \
    -DCMAKE_SKIP_INSTALL_RPATH=OFF \
    -DFREECAD_QT_VERSION=6 \
    -DFREECAD_USE_EXTERNAL_COIN_PIVY=OFF \
    -DFREECAD_USE_EXTERNAL_PYCXX=ON \
    -DFREECAD_USE_PCL=OFF \
    -DBUILD_FEM_NETGEN=OFF \
    -DBUILD_GUI=ON \
    -DOpenGL_GL_PREFERENCE=GLVND \
    -DENABLE_DEVELOPER_TESTS=OFF
%cmake_build

%install
%cmake_install

# Launchers on PATH
mkdir -p %{buildroot}%{_bindir}
ln -s ../%{_lib}/%{name}/bin/FreeCAD    %{buildroot}%{_bindir}/FreeCAD
ln -s ../%{_lib}/%{name}/bin/FreeCADCmd %{buildroot}%{_bindir}/FreeCADCmd
ln -s FreeCAD    %{buildroot}%{_bindir}/freecad
ln -s FreeCADCmd %{buildroot}%{_bindir}/freecadcmd

# Desktop integration files land under the private prefix's share/; move the
# ones the desktop actually looks for into /usr/share.
for d in applications metainfo icons pixmaps mime thumbnailers; do
    if [ -d %{buildroot}%{_libdir}/%{name}/share/$d ]; then
        mkdir -p %{buildroot}%{_datadir}
        mv %{buildroot}%{_libdir}/%{name}/share/$d %{buildroot}%{_datadir}/
    fi
done

# Development files for the bundled libraries are of no use outside the
# build: nothing can link against a private prefix.
rm -rf %{buildroot}%{_includedir}
rm -rf %{buildroot}%{_libdir}/%{name}/lib/cmake
rm -rf %{buildroot}%{_libdir}/%{name}/lib/pkgconfig
rm -rf %{buildroot}%{_libdir}/%{name}/share/pkgconfig
rm -rf %{buildroot}%{_libdir}/%{name}/include
find %{buildroot}%{_libdir}/%{name}/lib -maxdepth 1 -name '*.a' -delete

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/org.freecad.FreeCAD.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/*.metainfo.xml
# Smoke test: the console app must start, build a solid, and load the bundled
# pivy. RUNPATH is the final absolute path, so point the loader at the
# buildroot copy for this run only.
LD_LIBRARY_PATH=%{buildroot}%{_libdir}/%{name}/lib \
    %{buildroot}%{_libdir}/%{name}/bin/FreeCADCmd -c \
    'import FreeCAD, Part; from pivy import coin; assert Part.makeBox(1, 2, 3).Volume == 6; print(FreeCAD.Version())'

%files
%license LICENSE
%{_bindir}/FreeCAD
%{_bindir}/FreeCADCmd
%{_bindir}/freecad
%{_bindir}/freecadcmd
%{_libdir}/%{name}/
%{_datadir}/%{name}/
%{_docdir}/%{name}/
%{_datadir}/applications/*.desktop
%{_metainfodir}/*.metainfo.xml
%{_datadir}/icons/hicolor/*/*/*
%{_datadir}/pixmaps/*
%{_datadir}/mime/packages/*.xml
%{_datadir}/thumbnailers/*
%{python3_sitelib}/freecad/

%changelog
* Mon Dec 14 2026 Dexxiez <toby@boulton.net.au> - 26.3-2
- Rebuild for PySide6/Shiboken6 6.12

* Sat Dec 05 2026 Dexxiez <toby@boulton.net.au> - 26.3-1
- Initial package, tracking upstream releases with bundled Coin3D and pivy
