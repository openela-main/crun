%global krun_opts %{nil}
%global wasmedge_opts %{nil}
%global blake3_opts --enable-embedded-blake3

%if %{defined copr_username}
%define copr_build 1
%endif

# krun and wasm support only on aarch64 and x86_64
%ifarch aarch64 || x86_64

# Disable wasmedge on rhel 10 until EPEL10 is in place, otherwise it causes
# build issues on copr
%if %{defined fedora} || (%{defined copr_build} && %{defined rhel} && 0%{?rhel} < 10)
%global wasm_support 1
%global wasmedge_support 1
%global wasmedge_opts --with-wasmedge
%endif

# krun only exists on fedora
%if %{defined fedora}
%global krun_support 1
%global krun_opts --with-libkrun
%endif

%endif


Summary: OCI runtime written in C
Name: crun
%if %{defined copr_build}
Epoch: 102
%endif
# DO NOT TOUCH the Version string!
# The TRUE source of this specfile is:
# https://github.com/containers/crun/blob/main/rpm/crun.spec
# If that's what you're reading, Version must be 0, and will be updated by Packit for
# copr and koji builds.
# If you're reading this on dist-git, the version is automatically filled in by Packit.
Version: 1.31
Release: 1%{?dist}
URL: https://github.com/containers/%{name}
Source0: %{url}/releases/download/%{version}/%{name}-%{version}.tar.zst
License: GPL-2.0-only
%if %{defined golang_arches_future}
ExclusiveArch: %{golang_arches_future}
%else
ExclusiveArch: aarch64 ppc64le riscv64 s390x x86_64
%endif
BuildRequires: autoconf
BuildRequires: automake
BuildRequires: gcc
BuildRequires: git-core
BuildRequires: gperf
BuildRequires: libcap-devel
%if %{defined krun_support}
BuildRequires: libkrun-devel
%endif
BuildRequires: systemd-devel
BuildRequires: json-c-devel >= 0.14
BuildRequires: libseccomp-devel
BuildRequires: python3-libmount
BuildRequires: libtool
BuildRequires: criu-devel >= 3.17.1-2
Recommends: criu >= 3.17.1
Recommends: criu-libs
%if %{defined wasmedge_support}
BuildRequires: wasmedge-devel
%endif
BuildRequires: python
BuildRequires: glibc-static
Requires: (container-selinux >= 4:2.240.0-3 if selinux-policy)
Provides: oci-runtime

%description
%{name} is a OCI runtime

%if %{defined krun_support}
%package krun
Summary: %{name} with libkrun support
Requires: libkrun
Requires: %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Provides: krun = %{?epoch:%{epoch}:}%{version}-%{release}

%description krun
krun is a symlink to the %{name} binary, with libkrun as an additional dependency.
%endif

%if %{defined wasm_support}
%package wasm
Summary: %{name} with wasm support
Requires: %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
# wasm packages are not present on RHEL yet and are currently a PITA to test
# Best to only include wasmedge as weak dep on rhel
%if %{defined fedora}
Requires: wasm-library
%endif
Recommends: wasmedge

%description wasm
%{name}-wasm is a symlink to the %{name} binary, with wasm as an additional dependency.
%endif

%prep
%autosetup -Sgit -n %{name}-%{version}

%build
./autogen.sh
%configure --disable-silent-rules %{krun_opts} %{wasmedge_opts} %{blake3_opts}
%make_build

%install
%make_install prefix=%{_prefix}
rm -rf %{buildroot}%{_prefix}/lib*

# Placeholder check to silence rpmlint
%check

%files
%license COPYING
%{_bindir}/%{name}
%{_includedir}/libcrun.h
%{_mandir}/man1/%{name}.1.gz

%if %{defined krun_support}
%files krun
%license COPYING
%{_bindir}/krun
%{_mandir}/man1/krun.1.gz
%endif

%if %{defined wasm_support}
%files wasm
%license COPYING
%{_bindir}/%{name}-wasm
%endif

%changelog
* Thu Dec 17 2026 Jindrich Novy <jnovy@redhat.com> - 1.31-1
- update to https://github.com/containers/crun/releases/tag/1.31
- CVE-2026-115520: refuse external mount keys that CRIU cannot read back
- Resolves: RHEL-324509

* Fri Sep 25 2026 Jindrich Novy <jnovy@redhat.com> - 1.30.1-1
- update to https://github.com/containers/crun/releases/tag/1.30.1
- Resolves: RHEL-260475

* Thu Aug 13 2026 Jindrich Novy <jnovy@redhat.com> - 1.29.1-1
- update to https://github.com/containers/crun/releases/tag/1.29.1
- Resolves: RHEL-185736

* Wed Jun 17 2026 Jindrich Novy <jnovy@redhat.com> - 1.28-1
- update to https://github.com/containers/crun/releases/tag/1.28
- Resolves: RHEL-185736
* Mon Apr 20 2026 Jindrich Novy <jnovy@redhat.com> - 1.27-1
- update to https://github.com/containers/crun/releases/tag/1.27
- add conditional Requires on container-selinux for SELinux-enabled systems
- Resolves: RHEL-164639
- Resolves: RHEL-169517

* Fri Feb 27 2026 Jindrich Novy <jnovy@redhat.com> - 1.26-2
- use %%configure macro instead of ./configure to inject RPM hardening flags
  (stack protector, FORTIFY_SOURCE)
- Resolves: RHEL-152226

* Wed Jan 21 2026 Jindrich Novy <jnovy@redhat.com> - 1.26-1
- update to https://github.com/containers/crun/releases/tag/1.26
- Resolves: RHEL-114419

* Tue Dec 09 2025 Jindrich Novy <jnovy@redhat.com> - 1.25.1-1
- update to https://github.com/containers/crun/releases/tag/1.25.1
- Resolves: RHEL-116095

* Tue Sep 16 2025 Jindrich Novy <jnovy@redhat.com> - 1.24-1
- update to https://github.com/containers/crun/releases/tag/1.24
- Related: RHEL-111917

* Mon Aug 04 2025 Jindrich Novy <jnovy@redhat.com> - 1.23.1-1
- update to https://github.com/containers/crun/releases/tag/1.23.1
- Related: RHEL-80817

* Mon Jul 28 2025 Jindrich Novy <jnovy@redhat.com> - 1.23-1
- update to https://github.com/containers/crun/releases/tag/1.23
- Related: RHEL-80817

* Thu Jul 03 2025 Jindrich Novy <jnovy@redhat.com> - 1.22-1
- update to https://github.com/containers/crun/releases/tag/1.22
- Related: RHEL-80817

* Wed Apr 02 2025 Jindrich Novy <jnovy@redhat.com> - 1.21-1
- update to https://github.com/containers/crun/releases/tag/1.21
- Related: RHEL-80817

* Tue Mar 18 2025 Jindrich Novy <jnovy@redhat.com> - 1.20-2
- fix gating.yaml
- Related: RHEL-80817

* Wed Feb 05 2025 Jindrich Novy <jnovy@redhat.com> - 1.20-1
- update to https://github.com/containers/crun/releases/tag/1.20
- Related: RHEL-58990

* Thu Jan 02 2025 Jindrich Novy <jnovy@redhat.com> - 1.19.1-1
- update to https://github.com/containers/crun/releases/tag/1.19.1
- Related: RHEL-58990

* Mon Dec 09 2024 Jindrich Novy <jnovy@redhat.com> - 1.19-1
- update to https://github.com/containers/crun/releases/tag/1.19
- Related: RHEL-58990

* Mon Nov 25 2024 Jindrich Novy <jnovy@redhat.com> - 1.18.2-1
- update to https://github.com/containers/crun/releases/tag/1.18.2
- Related: RHEL-58992
