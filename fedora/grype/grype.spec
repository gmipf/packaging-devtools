# grype ships official, fully static Go binaries per release (goreleaser). We
# repackage the upstream linux_amd64 binary instead of building from source — no
# Go toolchain or vendored modules, and COPR's source build has no network
# anyway (enable_net=off). Hence x86_64-only and no debuginfo.
%global debug_package %{nil}

Name:           grype
Version:        0.124.0
Release:        1%{?dist}
Summary:        Vulnerability scanner for container images, filesystems and SBOMs

License:        Apache-2.0
URL:            https://github.com/anchore/grype
# Official upstream release tarball, VENDORED verbatim (committed flat next to
# this spec) so the COPR build is hermetic/offline — the project runs
# enable_net=off and COPR's source build has no network. It is byte-for-byte the
# upstream artifact: its SHA256 is exactly the one published in Anchore's
# cosign-signed checksums.txt for this release. The upstream-release watcher
# refreshes it on version bumps (re-verifying that published checksum). It
# bundles LICENSE/README/CHANGELOG, so no separate doc source is needed.
# Provenance:
#   %%{url}/releases/download/v%%{version}/%%{name}_%%{version}_linux_amd64.tar.gz
Source0:        %{name}_%{version}_linux_amd64.tar.gz

# We repackage upstream's amd64 binary -> x86_64 only.
ExclusiveArch:  x86_64

# grype has no native man-page generator (cobra, no `man`/`docs` subcommand), so
# we render one from its --help/--version output at build time.
BuildRequires:  help2man

%description
grype (by Anchore) is a vulnerability scanner for container images, filesystems
and SBOMs. It matches installed packages across many ecosystems against known
CVEs and other advisories, integrates with syft-generated SBOMs, and is widely
used as the vulnerability-scanning stage in software supply-chain pipelines.

%prep
# Upstream tarball is flat (grype, LICENSE, README.md, CHANGELOG.md — no top dir):
# create the build dir ourselves and unpack into it.
%setup -q -c -T
tar xzf %{SOURCE0}

%build
chmod +x %{name}
# Upstream ships CHANGELOG.md mode 0600 in the tarball; %%doc would install it
# non-readable (rpmlint E: non-readable). Normalise the bundled doc/license
# modes so they land world-readable regardless of upstream's archive perms.
chmod 0644 README.md CHANGELOG.md LICENSE
# Shell completions: grype is cobra-based and ships no man page generator, but it
# can emit its own completion scripts. Generate them from the exact binary we
# ship so they always match this version (no network/config needed) — the same
# "render docs straight from the shipped binary" approach as syft.
./%{name} completion bash > %{name}.bash
./%{name} completion zsh  > _%{name}
./%{name} completion fish > %{name}.fish

# Man page: rendered from --help/--version of the exact binary we ship (a
# top-level page; per-subcommand detail stays in `grype <cmd> --help`).
# Version-matched by construction, no network — same idea as the completions.
help2man --no-info --name='vulnerability scanner for container images, filesystems and SBOMs' \
  ./%{name} > %{name}.1

%install
install -D -p -m0755 %{name} %{buildroot}%{_bindir}/%{name}
install -D -p -m0644 %{name}.1 %{buildroot}%{_mandir}/man1/%{name}.1
install -D -p -m0644 %{name}.bash %{buildroot}%{_datadir}/bash-completion/completions/%{name}
install -D -p -m0644 _%{name} %{buildroot}%{_datadir}/zsh/site-functions/_%{name}
install -D -p -m0644 %{name}.fish %{buildroot}%{_datadir}/fish/vendor_completions.d/%{name}.fish

%check
# Selftest of what this package ships, run on the builder (the binary is static
# Go and needs nothing from the buildroot): it must start and report exactly the
# version this spec packages -- a stale or swapped vendored binary fails here --
# and the docs rendered from it must not be silently empty: a generator that
# falls back to nothing still leaves a green build. The man page is already
# compressed by now, hence zcat -f.
v=$(%{buildroot}%{_bindir}/%{name} --version)
echo "$v"
case " $v " in
  *[!0-9.]%{version}[!0-9.]*) ;;
  *) echo "error: %{name} --version does not report %{version}" >&2; exit 1 ;;
esac
zcat -f %{buildroot}%{_mandir}/man1/%{name}.1* > %{name}.1.check
# help2man stamps the version it read from the binary into .TH.
grep -q '^\.TH .*%{version}' %{name}.1.check
test "$(wc -l < %{name}.1.check)" -gt 20
for f in %{buildroot}%{_datadir}/bash-completion/completions/%{name} \
         %{buildroot}%{_datadir}/zsh/site-functions/_%{name} \
         %{buildroot}%{_datadir}/fish/vendor_completions.d/%{name}.fish; do
  grep -q %{name} "$f"
done

%files
%license LICENSE
%doc README.md CHANGELOG.md
%{_bindir}/%{name}
%{_mandir}/man1/%{name}.1*
%{_datadir}/bash-completion/completions/%{name}
%{_datadir}/zsh/site-functions/_%{name}
%{_datadir}/fish/vendor_completions.d/%{name}.fish

%changelog
* Thu Dec 17 2026 gmipf <gmipf64@gmail.com> - 0.124.0-1
- Automated sync to upstream grype release v0.124.0; re-vendored linux_amd64 tarball (checked against the signed checksums), Release reset to 1.

* Wed Nov 18 2026 gmipf <gmipf64@gmail.com> - 0.122.1-1
- Automated sync to upstream grype release v0.122.1; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Tue Nov 17 2026 gmipf <gmipf64@gmail.com> - 0.122.0-1
- Automated sync to upstream grype release v0.122.0; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Tue Nov 10 2026 gmipf <gmipf64@gmail.com> - 0.121.3-1
- Automated sync to upstream grype release v0.121.3; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Fri Nov 06 2026 gmipf <gmipf64@gmail.com> - 0.121.2-1
- Automated sync to upstream grype release v0.121.2; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Mon Nov 02 2026 gmipf <gmipf64@gmail.com> - 0.121.1-1
- Automated sync to upstream grype release v0.121.1; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Tue Oct 20 2026 gmipf <gmipf64@gmail.com> - 0.121.0-1
- Automated sync to upstream grype release v0.121.0; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Wed Oct 07 2026 gmipf <gmipf64@gmail.com> - 0.120.1-1
- Automated sync to upstream grype release v0.120.1; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Fri Oct 02 2026 gmipf <gmipf64@gmail.com> - 0.120.0-1
- Automated sync to upstream grype release v0.120.0; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Fri Sep 18 2026 gmipf <gmipf64@gmail.com> - 0.119.0-1
- Automated sync to upstream grype release v0.119.0; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Fri Aug 28 2026 gmipf <gmipf64@gmail.com> - 0.118.0-1
- Automated sync to upstream grype release v0.118.0; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Tue Aug 11 2026 gmipf <gmipf64@gmail.com> - 0.117.0-1
- Automated sync to upstream grype release v0.117.0; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Wed Jul 29 2026 gmipf <gmipf64@gmail.com> - 0.116.1-1
- Automated sync to upstream grype release v0.116.1; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Fri Jul 17 2026 gmipf <gmipf64@gmail.com> - 0.116.0-1
- Automated sync to upstream grype release v0.116.0; re-vendored linux_amd64 tarball (SHA256-verified), Release reset to 1.

* Wed Jul 01 2026 gmipf <gmipf64@gmail.com> - 0.115.0-1
- Initial package: repackage upstream static linux_amd64 binary (Apache-2.0),
  SHA256-verified against Anchore's signed checksums.txt; ship a help2man-rendered
  man page and bash/zsh/fish completions, all generated from the shipped binary
