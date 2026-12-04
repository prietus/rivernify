Name:           rivernify
Version:        0.1.0
Release:        1%{?dist}
Summary:        Notifications and a notification centre for river and rivermonad

License:        BSD-3-Clause
URL:            https://github.com/prietus/rivernify
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel

Requires:       python3
Requires:       python3-gobject
Requires:       python3-cairo
Requires:       gtk4
# Gtk4LayerShell, loaded with gi and ctypes.
Requires:       gtk4-layer-shell
Requires:       gdk-pixbuf2
# With rivermonad a click goes to the window of the application, focusing it
# dismisses its notifications and the workspaces with notifications are
# known; without it the rest works alike.
Recommends:     rivermonad
Recommends:     libnotify

Provides:       desktop-notification-daemon

%description
rivernify is the notification daemon and a notification centre for river
and rivermonad. A notification arrives as a banner in the corner of the
screen and then stays in the centre, a pile that spreads into a list;
everything that moves is a spring.


%prep
%autosetup -n %{name}-%{version}
%py3_shebang_fix rivernify


%build
# Nothing to build: rivernify is a single Python script.


%install
install -Dpm 0755 rivernify %{buildroot}%{_bindir}/rivernify


%files
%license LICENSE
%doc README.md examples/config.json examples/style.css
%{_bindir}/rivernify


%changelog
* Fri Dec 04 2026 Carlos Prieto Ortiz <prietus@live.com> - 0.1.0-1
- First Fedora package
