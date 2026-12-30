Name:           eero-dashboard
Version:        %{?_version}%{!?_version:1.8.2}
Release:        %{?_release}%{!?_release:1}%{?dist}
Summary:        eero Custom Dashboard & Management Suite
License:        MIT
URL:            https://github.com/EnricoFlammini/Dashboard_EERO
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

Requires:       python3 >= 3.11, python3-pip, curl, ca-certificates, libjpeg-turbo, zlib
%{?systemd_requires}

%description
Self-hosted web dashboard and monitoring suite for Amazon eero mesh Wi-Fi
networks with Home Assistant MQTT discovery, multi-engine DNS sync, speed test
SLA analytics, guest Wi-Fi controls, native eero settings, and Apprise alerts.

%prep
%setup -q

%build
# Pure Python application; virtualenv dependencies are provisioned in %post.

%install
mkdir -p %{buildroot}/opt/eero-dashboard
mkdir -p %{buildroot}%{_sysconfdir}/eero-dashboard
mkdir -p %{buildroot}%{_unitdir}
mkdir -p %{buildroot}/var/lib/eero-dashboard

cp -r app %{buildroot}/opt/eero-dashboard/app
install -m 0644 requirements.txt BUILD_NUMBER changelog.md README.md %{buildroot}/opt/eero-dashboard/
install -m 0640 deploy/linux/eero-dashboard.env.example %{buildroot}%{_sysconfdir}/eero-dashboard/eero-dashboard.env
install -m 0644 deploy/linux/eero-dashboard.service %{buildroot}%{_unitdir}/eero-dashboard.service

%pre
getent group eero >/dev/null || groupadd -r eero
getent passwd eero >/dev/null || useradd -r -g eero -d /var/lib/eero-dashboard -s /sbin/nologin eero
exit 0

%post
if [ ! -d /opt/eero-dashboard/.venv ]; then
  python3 -m venv /opt/eero-dashboard/.venv
fi
/opt/eero-dashboard/.venv/bin/pip install --upgrade pip wheel >/dev/null
/opt/eero-dashboard/.venv/bin/pip install --no-cache-dir -r /opt/eero-dashboard/requirements.txt >/dev/null
chown -R eero:eero /opt/eero-dashboard /var/lib/eero-dashboard
%systemd_post eero-dashboard.service

%preun
%systemd_preun eero-dashboard.service

%postun
%systemd_postun_with_restart eero-dashboard.service

%files
%license LICENSE
%doc README.md changelog.md
/opt/eero-dashboard
%config(noreplace) %attr(0640, root, eero) %{_sysconfdir}/eero-dashboard/eero-dashboard.env
%{_unitdir}/eero-dashboard.service
%dir %attr(0750, eero, eero) /var/lib/eero-dashboard

%changelog
* Mon Dec 21 2026 Enrico Flammini <https://github.com/EnricoFlammini/Dashboard_EERO> - 1.8.2-1
- Initial native RPM packaging for Fedora, RHEL, Rocky Linux, and AlmaLinux.
