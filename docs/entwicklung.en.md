# Working on alpe

[Contributing](../CONTRIBUTING.md#english) · [Deutsch](entwicklung.md) · [Installation](installation.en.md)

These examples use the public alpe 1.1.0-rc.4 source. You can run the small tests without installing alpe or switching desktops.

## Getting started

Start in a directory with no existing `alpe` folder. Use `main` for changes to the current code. For the exact source at release time use the `v1.1.0-rc.4` tag.

```sh
git clone --branch main --single-branch https://github.com/alpe-shell/alpe.git
cd alpe
git status --short
```

Run the following commands from the repository root. Depending on the test you need Git, Node.js (tested here with version 26) or the Go version in [go.mod](../core/go.mod) or later. The [build](#building-and-running-more-tests) uses GNU Make and tools from `base-devel`.

## How the parts fit together

| Area | Where to start |
|---|---|
| Startup and diagnostics | The [user unit](../packaging/systemd/alpe.service) starts [`alpe`](../tools/alpe). The script selects the interface and hands off to [`alpe-dienst`](../core/cmd/alpe-dienst/). |
| Interface | Quickshell loads [shell.qml](../shell/shell.qml). [Modules](../shell/Modules/) contains views and [Services](../shell/Services/) holds shared state. |
| System access | [ShellBackend.qml](../shell/Services/ShellBackend.qml) connects the interface to the [Go service](../core/internal/server/) over a local socket. |
| Plugins | [PluginService.qml](../shell/Services/PluginService.qml) reads manifests. The [plugins](../plugins/) directory includes weather, precipitation radar and sport. [Adapting a plugin](plugins-anpassen.md) (in German) |
| Design and locking | The [KDE design](../design/kde/) provides settings. The build combines the [Plasma package](../lockscreen/org.alpe.desktop/) and [lock screen view](../shell/Modules/Lock/Alpe/). |
| Version and package | [Brand.qml](../shell/Common/Brand.qml) defines the version. The [Makefile](../Makefile) passes it to the service and lock screen package. The [PKGBUILD](../packaging/arch/PKGBUILD) names the Arch package. |

### An example from the control centre

Where does disk usage come from? When the widget is enabled and there is no active subscription for those values, `initializeDiskMounts` in [DgopService.qml](../shell/Services/DgopService.qml) requests an initial snapshot. The `dgop.meta` request goes through `ShellBackend` to the [Go handler](../core/internal/server/dgop/handlers.go).

The response may arrive late. If the interface already has a newer list, it discards the old result. The [corresponding test](../shell/tests/dgop-disk-mounts.test.mjs) simulates just such a response.

## Small tests

The example needs only Node.js. The test reads QML code and simulates service responses. It does not start a graphical session.

```sh
node --test shell/tests/dgop-disk-mounts.test.mjs
```

For an introduction to Go, these two packages test the program identifier and version comparisons. With a suitable local Go toolchain they need no external modules.

```sh
env GOTOOLCHAIN=local GOPROXY=off go -C core test -p 2 ./internal/brand ./internal/version
```

When changing code, add a case in [shell/tests](../shell/tests/) or a `*_test.go` file next to the affected package in [core](../core/). Use synthetic data and simulate device and service interactions. Repeat the same steps before and after a fix.

## Checking documentation

The [documentation checker](../tools/check_docs.py) needs only Python 3.10 or later. It also works in a source archive containing these files, without Git or network access. The second command tests the checker using [examples of common mistakes](../tests/test_check_docs.py).

```sh
python3 -IB tools/check_docs.py
python3 -IB -m unittest discover -s tests -p 'test_check_docs.py'
```

It checks local targets and headings in the Markdown links used here, images, language pairs, version references and key installation steps. For issue forms it examines links and text. Reports of possible personal data give the file and line. Review the changes yourself too. The checks cannot assess translation quality, verify external sites or GitHub rendering, or guarantee that all personal information has been removed.

## Building and running more tests

```sh
make build
```

This produces `build/alpe-dienst`, shell completions in `build/completions/` and the lock screen package in `build/plasma/org.alpe.desktop/`. The build leaves these files uninstalled. Building from a Git clone and running more Go tests may download modules. The [release source archive](installation.en.md#with-the-source-archive) includes the Go modules.

**For a broader run**, use an isolated test environment without personal data or access to your current desktop session. `make test` runs the Go tests in `core` first, then the JavaScript tests if Go succeeds. Check the output of both stages.

```sh
make test
git diff --check
git status --short
```

For interface changes, use a separate session to check focus, keyboard navigation, window sizes, light and dark colours and large text. Report the [devices and display layouts](geraete.md#english) you actually used. Login, locking and suspend still need separate checks.
