# Copyright (C) 2026 Qore Technologies, s.r.o.
# SPDX-License-Identifier: MIT
# Use the pinned source epoch for RPM headers and installed file timestamps.
%global source_date_epoch_from_changelog 1
%global use_source_date_epoch_as_buildtime 1
%if v"%{rpmversion}" >= v"4.20"
%global build_mtime_policy clamp_to_source_date_epoch
%else
%global clamp_mtime_to_source_date_epoch 1
%endif
%if 0%{?suse_version}
%global libname libnats3_13
%else
%global libname nats.c
%endif
Name: nats.c
Version: 3.13.0
Release: 1.qore%{?dist}
Summary: C client library for NATS with Qore module fixes
License: Apache-2.0
URL: https://github.com/nats-io/nats.c
Source0: https://snapshot.debian.org/archive/debian/20260914T142711Z/pool/main/n/nats.c/nats.c_%{version}.orig.tar.gz#/nats.c-%{version}.tar.gz
Patch0: nats.c-qore-fixes.patch
BuildRequires: cmake >= 3.18
BuildRequires: gcc-c++
BuildRequires: make
BuildRequires: pkgconfig(openssl) >= 3.0
%if 0%{?suse_version}
%description
C client library for NATS with Qore microservice endpoint and GC shutdown fixes.

%package -n %{libname}
Summary: C client library for NATS with Qore module fixes
%endif
Provides: nats.c(qore-module-fixes)%{?_isa} = 1
Provides: nats.c(qore-module-fixes) = 1

%description -n %{libname}
C client library for NATS, built with TLS host verification enabled and carrying
Qore's fixes for microservice endpoint close completion and GC shutdown.

%package devel
Summary: Development files for nats.c
Requires: %{libname}%{?_isa} = %{version}-%{release}
Requires: pkgconfig(openssl)
Provides: nats.c-devel(qore-module-fixes)%{?_isa} = 1
%description devel
Headers, pkg-config metadata and CMake files for developing with nats.c.

%if 0%{?suse_version}
%post -n %{libname} -p /sbin/ldconfig
%postun -n %{libname} -p /sbin/ldconfig
%endif

%prep
%autosetup -n nats-io-nats.c-78981ed -p1
%build
%{?set_build_flags}
cmake -S . -B build -G 'Unix Makefiles' \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_C_FLAGS_RELEASE=-DNDEBUG \
  -DCMAKE_INSTALL_PREFIX=%{_prefix} \
  -DCMAKE_INSTALL_LIBDIR=%{_lib} \
  -DCMAKE_SKIP_RPATH=ON \
  -DNATS_BUILD_WITH_TLS=ON \
  -DNATS_BUILD_TLS_FORCE_HOST_VERIFY=ON \
  -DNATS_BUILD_STREAMING=OFF \
  -DNATS_BUILD_EXAMPLES=OFF \
  -DNATS_BUILD_LIB_STATIC=OFF \
  -DNATS_BUILD_LIB_SHARED=ON \
  -DBUILD_TESTING=OFF
cmake --build build -- %{?_smp_mflags}
%install
DESTDIR=%{buildroot} cmake --install build
%check
# Verify the two exported Qore fix hooks are present in the built shared library.
nm -D %{buildroot}%{_libdir}/libnats.so.%{version} | grep -q 'qore_nats_micro_endpoint_subscribed_hook'
nm -D %{buildroot}%{_libdir}/libnats.so.%{version} | grep -q 'qore_nats_gc_thread_exit_hook'
%files -n %{libname}
%license LICENSE
%{_libdir}/libnats.so.*
%files devel
%{_includedir}/nats.h
%{_includedir}/nats/
%{_libdir}/libnats.so
%{_libdir}/pkgconfig/libnats.pc
%{_libdir}/cmake/cnats/
%changelog
* Fri Dec 18 2026 David Nichols <david@qore.org> - 3.13.0-1.qore
- Package nats.c 3.13.0 with Qore microservice endpoint and GC shutdown fixes.
