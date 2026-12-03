# Copyright (C) 2026 Qore Technologies, s.r.o.
# SPDX-License-Identifier: MIT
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
%global libname libnats
%endif
Name: nats-client
Version: 3.13.0
Release: 1.qore%{?dist}
Summary: NATS C client with JetStream and microservice support
License: Apache-2.0
URL: https://github.com/nats-io/nats.c
Source0: https://github.com/nats-io/nats.c/archive/refs/tags/v%{version}.tar.gz#/nats-client-%{version}.tar.gz
BuildRequires: cmake >= 3.13
BuildRequires: make
BuildRequires: gcc
BuildRequires: gcc-c++
BuildRequires: pkgconfig(openssl)
BuildRequires: nats-server >= 2.14.0

%description
NATS C client implementing core messaging, JetStream persistence, key-value
storage and microservices. TLS and hostname verification are enabled.
Deprecated NATS Streaming support is not built.

%package -n %{libname}
Summary: NATS client shared library
%description -n %{libname}
Shared NATS C client with TLS, JetStream and microservice support.

%package devel
Summary: Headers and CMake metadata for the NATS C client
Requires: %{libname}%{?_isa} = %{version}-%{release}
Requires: pkgconfig(openssl)
Provides: %{name}-static = %{version}-%{release}
%description devel
Headers, shared-library linker interface, static library and CMake imports.
The upstream CMake export references both library variants, so this package
ships both to provide a complete development interface. Applications may
link either cnats::nats or cnats::nats_static.

%if 0%{?suse_version}
%post -n %{libname} -p /sbin/ldconfig
%postun -n %{libname} -p /sbin/ldconfig
%endif

%prep
%autosetup -n nats.c-%{version}

%build
%{?set_build_flags}
cmake -S . -B build -G 'Unix Makefiles' \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_C_FLAGS_RELEASE=-DNDEBUG -DCMAKE_CXX_FLAGS_RELEASE=-DNDEBUG \
  -DCMAKE_INSTALL_PREFIX=%{_prefix} -DCMAKE_INSTALL_LIBDIR=%{_lib} \
  -DCMAKE_SKIP_INSTALL_RPATH=ON -DCMAKE_BUILD_RPATH_USE_ORIGIN=ON \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
  -DNATS_BUILD_WITH_TLS=ON -DNATS_BUILD_TLS_FORCE_HOST_VERIFY=ON \
  -DNATS_BUILD_STREAMING=OFF -DNATS_BUILD_EXAMPLES=OFF \
  -DNATS_BUILD_LIB_SHARED=ON -DNATS_BUILD_LIB_STATIC=ON -DBUILD_TESTING=ON
cmake --build build -- %{?_smp_mflags}

%install
DESTDIR=%{buildroot} cmake --install build

%check
export NATS_TEST_SERVER_EXE=%{_bindir}/nats-server
export NATS_TEST_SERVER_VERSION="$(nats-server --version)"
# Tests share fixed loopback ports and must run serially. Benchmarks have a
# separate upstream CTest label and are not correctness tests.
ctest --test-dir build --output-on-failure --no-tests=error -L '^test$' -j1 --timeout 600

%files -n %{libname}
%license LICENSE
%doc README.md
%{_libdir}/libnats.so.3.13{,.*}

%files devel
%license LICENSE
%{_includedir}/nats.h
%{_includedir}/nats/
%{_libdir}/libnats.so
%{_libdir}/libnats_static.a
%{_libdir}/cmake/cnats/
%{_libdir}/pkgconfig/libnats.pc

%changelog
* Fri Oct 02 2026 David Nichols <david@qore.org> - 3.13.0-1.qore
- Package the shared C client and complete CMake SDK with TLS verification.
- Run all upstream non-benchmark tests against an installed local NATS server.
