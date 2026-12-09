# Alpe – Bau, Installation, Prüfung und Quellarchiv (Plan Abschnitt 1 und 6.1).
#
#   make build                              Dienst (ohne eingebettete Oberfläche) und Sperrpaket nach $(BUILD)/
#   make install DESTDIR=… PREFIX=/usr      Paketbaum unter DESTDIR anlegen (das Paket setzt DESTDIR immer)
#   make test                               dieselben Prüfungen wie tools/test.sh
#   make dist                               Quellarchiv $(BUILD)/alpe-shell-<Version>.tar.gz mit vendorten Go-Modulen
#
# Die Version steht allein in shell/Common/Brand.qml (Plan 0.5 Nr. 2); der Dienst bekommt sie beim Bau.
# Der Dienst bettet die Oberfläche nicht ein (Bau ohne Tag «withshell», Plan Abschnitt 1): Er startet mit
# -c $(PREFIX)/share/alpe/shell. GOFLAGS aus der Umgebung (etwa -mod=vendor -buildmode=pie im Paketbau) gelten.

PREFIX ?= /usr
DESTDIR ?=
BUILD ?= build
GO ?= go
# Zusatz zu den ldflags für den Paketbau (etwa eine Build-ID); ersetzt die Versionsflags nicht
EXTRA_LDFLAGS ?=

BRAND_QML := shell/Common/Brand.qml
VERSION_SED := sed -n 's/.*property string version: "\([^"]*\)".*/\1/p'
VERSION := $(shell $(VERSION_SED) $(BRAND_QML) | head -1)
# Nur das eigene Repository zählt (nicht ein umschliessendes, etwa der Klon eines AUR-Pakets); im Quellarchiv
# steht der Commit in der Datei COMMIT, die «make dist» schreibt.
IM_REPO := $(shell [ "$$(git -C $(CURDIR) rev-parse --show-toplevel 2>/dev/null)" = "$(CURDIR)" ] && echo ja)
COMMIT := $(if $(IM_REPO),$(shell git rev-parse --short=8 HEAD),$(or $(shell cat COMMIT 2>/dev/null),unknown))
# Reproduzierbar, wenn SOURCE_DATE_EPOCH gesetzt ist (Paketbau); sonst die Zeit des Baus.
BUILD_TIME := $(shell date -u $${SOURCE_DATE_EPOCH:+-d @$$SOURCE_DATE_EPOCH} '+%Y-%m-%d_%H:%M:%S')
LDFLAGS := -s -w -X main.Version=$(VERSION) -X github.com/alpe-shell/alpe/core/internal/brand.Version=$(VERSION) \
	-X main.buildTime=$(BUILD_TIME) -X main.commit=$(COMMIT) $(EXTRA_LDFLAGS)

BUILD_ABS := $(abspath $(BUILD))
# golang/freetype (über go-qrcode im Dienst): Lizenztext der FTL, im Quellarchiv unter vendor/ (siehe dist)
FREETYPE := github.com/golang/freetype
FTL_VENDOR := core/vendor/$(FREETYPE)/licenses/ftl.txt
# sergi/go-diff (über go-git im Dienst): Apache-2.0 des Originals von Google in APACHE-LICENSE-2.0 der Modulwurzel;
# «go mod vendor» übernimmt den Namen nicht (kein Präfix unten), darum legt make dist die Datei dazu (Plan 0.8 Nr. 145)
GODIFF := github.com/sergi/go-diff
GODIFF_VENDOR := core/vendor/$(GODIFF)/APACHE-LICENSE-2.0
# Lizenztexte im Code des Dienstes, auf die NOTICE «im Ordner» verweist (install legt sie unter licenses/alpe-shell/ ab)
LIZENZ_IM_ORDNER := core/internal/highlight/COPYING core/pkg/ipp/LICENSE
SHARE := $(DESTDIR)$(PREFIX)/share/alpe

# Werkzeuge, die Nutzer brauchen – ausdrücklich, keine Wildcard (Plan 0.8 Nr. 109 (3)). Prüf- und
# Entwicklungsskripte (test.sh, test-commit.sh, node-tests.py, namen-*, werte-*, neue-dateien-pruefen.sh,
# release-pruefen.sh, standbild.py, build-basemap.py, radar-probe.py, backend.sh) kommen nicht ins Paket.
TOOLS := alpe activate-plugins.py design.py einrichten.sh entfernen.sh fastfetch.py hyprlock2qml.py kde-sitzung.sh \
	kopfleiste.py kuerzel.py lockscreen.sh maclock.sh titelleisten.py umzug.py hypr_einrichten.py hypr-startzeilen.sh
# Plan 7.12 (D4.1, Frage H2 (a) bis zum Entscheid): die Vorlagen des Deployers für Hyprland, eine Quelle – unter
# share/alpe/hypr liest sie tools/hypr_einrichten.py (../hypr), im Repository unter core/internal/config/embedded
HYPR_VORLAGEN := hyprland.lua hypr-binds.lua hypr-binds-user.lua hypr-colors.lua hypr-cursor.lua hypr-input.lua \
	hypr-layout.lua hypr-outputs.lua hypr-windowrules.lua

# Was aus shell/ und plugins/ nicht ins Paket gehört: Tests und Testdaten (dieselbe Liste wie beim Einbetten,
# core/shell-test-excludes.txt), Werkzeuge der Entwicklung, Zwischendateien.
EXCLUDES := --exclude-from=core/shell-test-excludes.txt --exclude=.qmlls.ini --exclude=__pycache__ \
	--exclude='*.qmlc' --exclude='*.jsc' --exclude='./translations/*.py' --exclude=./scripts/qmllint-entrypoints.sh

.PHONY: all build dienst sperrpaket vervollstaendigung install test dist help

# Sperrpaket für den KDE-Sperrbildschirm, beim Bau zusammengesetzt (Plan 6.1, 0.8 Nr. 86)
SPERR := $(BUILD_ABS)/plasma/org.alpe.desktop
SPERR_MARKE := alpe-sperrpaket
# Liegt unter PREFIX ein Sperrpaket ohne Marke, bricht «install» ab; ALT_SPERRPAKET=ueberschreiben ersetzt es (E4.7).
# Nur von der Befehlszeile (E4.11, Auflage zu E4.7): eine liegengebliebene Umgebungsvariable löst das Ersetzen nie aus.
ALT_SPERRPAKET_BEFEHL := $(if $(filter command line,$(origin ALT_SPERRPAKET)),$(ALT_SPERRPAKET))
# F1.12 (Plan 0.8 Nr. 152 (14)): Liegt bei PREFIX im Home unter PREFIX/bin ein alpe, das nicht von «make install» stammt
# (der Verweis von Alpe 1.0 ins Repository, eine eigene Datei), bricht «install» ab; ALT_ALPE=ueberschreiben (nur auf
# der Befehlszeile, wie ALT_SPERRPAKET) ersetzt es. Von «make install» stammt nur der Verweis ../share/alpe/tools/alpe.
ALT_ALPE_BEFEHL := $(if $(filter command line,$(origin ALT_ALPE)),$(ALT_ALPE))
LOCKVIEW := shell/Modules/Lock/Alpe

all: build

build: dienst sperrpaket

# «build» baut immer neu. «install» nimmt Dienst und Sperrpaket, wie sie gebaut sind, und baut nur, was fehlt – im
# Paketbau läuft install in einem eigenen Schritt mit eigener Umgebung (makepkg: package(), RPM: %install); ein
# Neubau dort verlöre die GOFLAGS des Bauschritts (-buildmode=pie, Plan 6.2).
dienst:
	@test -n "$(VERSION)" || { echo "Version aus $(BRAND_QML) nicht lesbar"; exit 1; }
	@mkdir -p $(BUILD_ABS)
	cd core && CGO_ENABLED=0 $(GO) build -trimpath -buildvcs=false -ldflags '$(LDFLAGS)' -o $(BUILD_ABS)/alpe-dienst ./cmd/alpe-dienst
	@echo "gebaut: $(BUILD)/alpe-dienst $(VERSION) (ohne eingebettete Oberfläche)"
	$(MAKE) --no-print-directory vervollstaendigung

# Shell-Vervollständigungen für alpe-dienst, aus dem gebauten Dienst erzeugt (cobra «completion»; schreibt nichts
# ins Home). Im Paket: bash-completion, zsh site-functions, fish vendor_completions.d (Plan 6.1).
KOMPL := $(BUILD_ABS)/completions
vervollstaendigung: $(BUILD_ABS)/alpe-dienst
	@mkdir -p $(KOMPL)
	$(BUILD_ABS)/alpe-dienst completion bash > $(KOMPL)/alpe-dienst.bash
	$(BUILD_ABS)/alpe-dienst completion zsh > $(KOMPL)/_alpe-dienst
	$(BUILD_ABS)/alpe-dienst completion fish > $(KOMPL)/alpe-dienst.fish

$(KOMPL)/alpe-dienst.fish:
	$(MAKE) --no-print-directory vervollstaendigung

# Das Paket aus lockscreen/org.alpe.desktop, dazu die Ansicht aus shell/Modules/Lock/Alpe (HyprlockView.qml,
# layout.js und der ganze Ordner fonts) – der einzige Weg zu einem Sperrpaket (seit E4.11 kopiert «lockscreen.sh
# install» nichts mehr ins Home, Plan 0.8 Nr. 86 Variante A). Die Version in metadata.json kommt aus Brand.qml wie
# die des Dienstes (Plan 0.8 Nr. 86; tests/test_version.py).
sperrpaket:
	@test -n "$(VERSION)" || { echo "Version aus $(BRAND_QML) nicht lesbar"; exit 1; }
	rm -rf $(SPERR) $(SPERR).neu
	mkdir -p $(dir $(SPERR))
	cp -R lockscreen/org.alpe.desktop $(SPERR).neu
	cp $(LOCKVIEW)/HyprlockView.qml $(LOCKVIEW)/layout.js $(SPERR).neu/contents/lockscreen/
	cp -R $(LOCKVIEW)/fonts/. $(SPERR).neu/contents/lockscreen/fonts/
	sed 's/"Version": *"[^"]*"/"Version": "$(VERSION)"/' lockscreen/org.alpe.desktop/metadata.json > $(SPERR).neu/metadata.json
	@grep -q '"Version": "$(VERSION)"' $(SPERR).neu/metadata.json || { echo "Version in metadata.json nicht gesetzt"; exit 1; }
	# Marke (E4.7, Plan 0.8 Nr. 139 (2)): eine eigene Datei, metadata.json bleibt, wie es ist. «install» erkennt daran
	# ein Sperrpaket von 1.1; eine Kopie ohne Marke stammt aus «lockscreen.sh install» von 1.0 (oder von 1.1 vor E4.11).
	printf 'Alpe %s – zusammengesetzt von «make sperrpaket» (Plan 0.8 Nr. 139 (2))\n' '$(VERSION)' > $(SPERR).neu/$(SPERR_MARKE)
	# erst vollständig, dann an seinen Ort – ein abgebrochener Zusammenbau gilt für «install» nicht als fertig
	mv $(SPERR).neu $(SPERR)
	@echo "zusammengesetzt: $(BUILD)/plasma/org.alpe.desktop $(VERSION)"

$(BUILD_ABS)/alpe-dienst:
	$(MAKE) dienst

$(SPERR)/$(SPERR_MARKE):
	$(MAKE) sperrpaket

install: $(BUILD_ABS)/alpe-dienst $(SPERR)/$(SPERR_MARKE) $(KOMPL)/alpe-dienst.fish
	@# E4.7 (Plan 0.8 Nr. 139 (2)): vor allem anderen – liegt unter PREFIX ein Sperrpaket ohne die Marke von «make
	@# sperrpaket» (die Kopie aus 1.0, etwa ~/.local/share/plasma/shells beim Weg ohne Paket), Abbruch ohne eine Datei
	@# zu schreiben; mit ALT_SPERRPAKET=ueberschreiben (nur auf der Befehlszeile) wird es ersetzt – gelöscht wird die alte
	@# Kopie erst direkt vor dem Installieren des neuen Pakets (E4.11, Auflage zu E4.7: scheitert ein Schritt davor,
	@# bleibt sie, und plasmashellrc zeigt nicht ins Leere). Ein Paketbau in ein leeres DESTDIR trifft keines an.
	@ziel='$(DESTDIR)$(PREFIX)/share/plasma/shells/org.alpe.desktop'; \
	if { [ -e "$$ziel" ] || [ -L "$$ziel" ]; } && [ ! -f "$$ziel/$(SPERR_MARKE)" ]; then \
		if [ '$(ALT_SPERRPAKET_BEFEHL)' = ueberschreiben ]; then \
			echo "das Sperrpaket ohne Marke unter $$ziel wird ersetzt (ALT_SPERRPAKET=ueberschreiben)"; \
		else \
			echo "Abbruch: unter $$ziel liegt ein Sperrpaket ohne die Marke von «make sperrpaket» (Kopie aus Alpe 1.0?)."; \
			echo "Nichts installiert. Ersetzen mit: make install ALT_SPERRPAKET=ueberschreiben (auf der Befehlszeile)"; \
			[ '$(origin ALT_SPERRPAKET)' = environment ] && echo "(ALT_SPERRPAKET aus der Umgebung gilt nicht)"; exit 1; \
		fi; \
	fi
	@# F1.12 (Plan 0.8 Nr. 152 (14)): ebenso vor allem anderen – bin/alpe bei PREFIX im Home (siehe ALT_ALPE oben)
	@ziel='$(DESTDIR)$(PREFIX)/bin/alpe'; \
	case '$(PREFIX)/' in "$$HOME"/*) ;; *) ziel= ;; esac; \
	if [ -n "$$HOME" ] && [ -n "$$ziel" ] && { [ -e "$$ziel" ] || [ -L "$$ziel" ]; } \
		&& [ "$$(readlink "$$ziel" 2>/dev/null)" != ../share/alpe/tools/alpe ]; then \
		if [ '$(ALT_ALPE_BEFEHL)' = ueberschreiben ]; then \
			echo "$$ziel stammt nicht von «make install» und wird ersetzt (ALT_ALPE=ueberschreiben)"; \
		else \
			echo "Abbruch: $$ziel stammt nicht von «make install» ($$( [ -L "$$ziel" ] && echo "Verweis auf $$(readlink "$$ziel") – von Alpe 1.0?" || echo "eigene Datei"))."; \
			echo "Nichts installiert. Zuerst «alpe umzug» (er nimmt den Verweis von 1.0 ins Archiv), oder ersetzen mit:"; \
			echo "make install PREFIX=$(PREFIX) ALT_ALPE=ueberschreiben (auf der Befehlszeile)"; \
			[ '$(origin ALT_ALPE)' = environment ] && echo "(ALT_ALPE aus der Umgebung gilt nicht)"; exit 1; \
		fi; \
	fi
	install -Dm755 $(BUILD_ABS)/alpe-dienst $(DESTDIR)$(PREFIX)/bin/alpe-dienst
	install -d $(SHARE)/shell $(SHARE)/plugins $(SHARE)/tools $(SHARE)/design $(SHARE)/lockscreen $(SHARE)/assets
	# Logo für fastfetch: tools/fastfetch.py liest ../assets/fastfetch-logo.txt (Baum spiegelt das Repo, Plan 1)
	install -m644 assets/fastfetch-logo.txt $(SHARE)/assets/fastfetch-logo.txt
	tar -C shell $(EXCLUDES) -cf - . | tar -C $(SHARE)/shell --no-same-owner -xf -
	tar -C plugins $(EXCLUDES) -cf - . | tar -C $(SHARE)/plugins --no-same-owner -xf -
	tar -C design --exclude=__pycache__ -cf - . | tar -C $(SHARE)/design --no-same-owner -xf -
	# E4.11 (Plan 6.1, Frage 3 vom 27.11.2026, Option (a)): unter share/alpe/lockscreen nur die neutrale Vorlage, die
	# lockscreen.sh liest; das Sperrpaket selbst liegt einmal unter share/plasma/shells (kein Doppelgänger)
	install -m644 lockscreen/hyprlock.conf $(SHARE)/lockscreen/hyprlock.conf
	install -d $(SHARE)/hypr
	for v in $(HYPR_VORLAGEN); do install -m644 core/internal/config/embedded/$$v $(SHARE)/hypr/$$v || exit 1; done
	for t in $(TOOLS); do \
		if [ -x tools/$$t ]; then install -m755 tools/$$t $(SHARE)/tools/$$t; else install -m644 tools/$$t $(SHARE)/tools/$$t; fi || exit 1; \
	done
	@ziel='$(DESTDIR)$(PREFIX)/share/plasma/shells/org.alpe.desktop'; \
	if { [ -e "$$ziel" ] || [ -L "$$ziel" ]; } && [ ! -f "$$ziel/$(SPERR_MARKE)" ] && [ '$(ALT_SPERRPAKET_BEFEHL)' = ueberschreiben ]; then \
		echo "rm -rf $$ziel (Sperrpaket ohne Marke, ALT_SPERRPAKET=ueberschreiben)"; rm -rf "$$ziel" || exit 1; \
	fi
	install -d $(DESTDIR)$(PREFIX)/share/plasma/shells/org.alpe.desktop
	tar -C $(SPERR) -cf - . | tar -C $(DESTDIR)$(PREFIX)/share/plasma/shells/org.alpe.desktop --no-same-owner -xf -
	# N6 (Prüfer zu E4.9): tar entpackt über eine Entwicklungskopie (PREFIX=~/.local); deren Marke alpe-entwicklung
	# bliebe liegen, und ein späteres «alpe entwicklung aus» löschte die Kopie vom Weg ohne Paket
	rm -f $(DESTDIR)$(PREFIX)/share/plasma/shells/org.alpe.desktop/alpe-entwicklung
	install -d $(DESTDIR)$(PREFIX)/bin
	ln -sfn ../share/alpe/tools/alpe $(DESTDIR)$(PREFIX)/bin/alpe
	# Unit und Desktop-Dateien: Pfade auf PREFIX umgeschrieben (im Repository stehen sie für PREFIX=/usr). Seit E4.3c
	# (Plan 0.8 Nr. 150 (3)) startet die Shell-Desktop-Datei /usr/bin/alpe start mit festem Pfad wie ExecStart der Unit;
	# Notizblock und alpe-open rufen alpe-dienst weiter aus dem PATH.
	install -d $(DESTDIR)$(PREFIX)/lib/systemd/user $(DESTDIR)$(PREFIX)/share/applications
	sed 's#/usr/bin/#$(PREFIX)/bin/#g' packaging/systemd/alpe.service > $(DESTDIR)$(PREFIX)/lib/systemd/user/alpe.service
	chmod 644 $(DESTDIR)$(PREFIX)/lib/systemd/user/alpe.service
	for d in io.github.alpe_shell.Alpe io.github.alpe_shell.Alpe.Notepad alpe-open; do \
		sed -e 's#/usr/share/alpe/#$(PREFIX)/share/alpe/#g' -e 's#/usr/bin/#$(PREFIX)/bin/#g' packaging/desktop/$$d.desktop > $(DESTDIR)$(PREFIX)/share/applications/$$d.desktop \
			&& chmod 644 $(DESTDIR)$(PREFIX)/share/applications/$$d.desktop || exit 1; \
	done
	# Symbol der App-ID: das Alpe-Zeichen (CC-BY-SA-4.0, Alpe-Projekt; NOTICE «Logo und Name», Plan 0.8 Nr. 142)
	install -Dm644 assets/logo/logo/alpe-zeichen.svg $(DESTDIR)$(PREFIX)/share/icons/hicolor/scalable/apps/io.github.alpe_shell.Alpe.svg
	install -Dm644 $(KOMPL)/alpe-dienst.bash $(DESTDIR)$(PREFIX)/share/bash-completion/completions/alpe-dienst
	install -Dm644 $(KOMPL)/_alpe-dienst $(DESTDIR)$(PREFIX)/share/zsh/site-functions/_alpe-dienst
	install -Dm644 $(KOMPL)/alpe-dienst.fish $(DESTDIR)$(PREFIX)/share/fish/vendor_completions.d/alpe-dienst.fish
	install -Dm644 LICENSE $(DESTDIR)$(PREFIX)/share/licenses/alpe-shell/LICENSE
	install -Dm644 NOTICE $(DESTDIR)$(PREFIX)/share/licenses/alpe-shell/NOTICE
	# Anleitung für fremde Plugins als Doku (Plan 0.8 Nr. 154 (3)): der Umzug nennt diesen Pfad
	install -Dm644 docs/plugins-anpassen.md $(DESTDIR)$(PREFIX)/share/doc/alpe-shell/plugins-anpassen.md
	# Quickshell nach einem Update von Qt neu bauen, ebenso als Doku (Plan 0.8 Nr. 160 (9))
	install -Dm644 docs/nach-qt-update.md $(DESTDIR)$(PREFIX)/share/doc/alpe-shell/nach-qt-update.md
	# Lizenztexte der Teile Dritter, die nicht unter MIT stehen (NOTICE): GPL-3.0 für go-udev im Dienst
	install -Dm644 LICENSES/GPL-3.0-only.txt $(DESTDIR)$(PREFIX)/share/licenses/alpe-shell/GPL-3.0-only.txt
	# FreeType License für golang/freetype im Dienst (Alpe wählt die FTL, NOTICE): die Originaldatei unverändert – aus
	# dem vendor-Baum des Quellarchivs, sonst (Bau im Repository) aus dem Modul-Cache
	src=$(FTL_VENDOR); \
	if [ ! -f "$$src" ]; then \
		dir="$$(cd core && $(GO) list -mod=readonly -m -f '{{.Dir}}' $(FREETYPE))"; \
		[ -n "$$dir" ] || { echo "Lizenztext von $(FREETYPE) fehlt: weder $(FTL_VENDOR) noch das Modul im Modul-Cache (go mod download $(FREETYPE))"; exit 1; }; \
		src="$$dir/licenses/ftl.txt"; \
	fi; \
	install -Dm644 "$$src" $(DESTDIR)$(PREFIX)/share/licenses/alpe-shell/FTL.txt
	# Lizenztexte von Teilen Dritter im Code des Dienstes, auf die NOTICE «im Ordner» verweist (MIT von highlight,
	# Apache-2.0 von ipp): unverändert, mit ihrem Pfad im Quellbaum unter licenses/alpe-shell/ (Befund vom Mac,
	# Nachtlauf vom 08.12.2026, 1.2). Die Texte der Oberfläche liegen mit ihr unter share/alpe/shell.
	for f in $(LIZENZ_IM_ORDNER); do \
		install -Dm644 "$$f" "$(DESTDIR)$(PREFIX)/share/licenses/alpe-shell/$$f" || exit 1; \
	done
	# Lizenztexte der vendorten Go-Module, darunter die in alpe-dienst gelinkten (Plan 0.8 Nr. 131, 145): Liegt core/vendor
	# vor (Quellarchiv von make dist), kommen alle Dateien mit den neun Präfixen von «go mod vendor» (AUTHORS, CONTRIBUTORS,
	# COPYLEFT, COPYING, COPYRIGHT, LEGAL, LICENSE, NOTICE, PATENTS) und die von make dist dazugelegte APACHE-LICENSE-2.0
	# von go-diff je Modul unverändert nach licenses/alpe-shell/vendor/<Modul>/ (Pfad wie unter core/vendor). go selbst
	# nimmt aus den Elternordnern bis zur Modulwurzel nur Namen, die gross geschrieben mit einem Präfix beginnen, und aus
	# den Paketordnern alle Dateien; hier wird bewusst ohne Rücksicht auf Gross- und Kleinschreibung gesucht (auch ein
	# «License» im Paketordner kommt mit) und ohne Go-Quelltext (license.go ist Code). Im Repository gibt es kein
	# core/vendor.
	if [ -d core/vendor ]; then \
		for f in $$(cd core/vendor && find . -type f \( -iname 'AUTHORS*' -o -iname 'CONTRIBUTORS*' -o -iname 'COPYLEFT*' \
				-o -iname 'COPYING*' -o -iname 'COPYRIGHT*' -o -iname 'LEGAL*' -o -iname 'LICENSE*' -o -iname 'NOTICE*' \
				-o -iname 'PATENTS*' -o -path './$(GODIFF)/APACHE-LICENSE-2.0' \) ! -name '*.go' -printf '%P\n' \
				| LC_ALL=C sort); do \
			install -Dm644 "core/vendor/$$f" "$(DESTDIR)$(PREFIX)/share/licenses/alpe-shell/vendor/$$f" || exit 1; \
		done; \
	fi

test:
	bash tools/test.sh

# Quellarchiv aus dem eingecheckten Stand (git archive HEAD), Go-Module vendort, damit der Paketbau ohne Netz
# läuft (Plan 6.2). Version und Commit kommen aus HEAD, nicht aus dem Arbeitsbaum. Reproduzierbar: feste
# Reihenfolge, Besitzer 0, Modi unabhängig von der umask, Zeit des Commits, gzip ohne Namen und Zeit. Das Ergebnis
# hängt noch an der Go-Version, die vendort (vendor/modules.txt).
dist:
	@test -n "$(IM_REPO)" || { echo "make dist braucht dieses Git-Repository ($(CURDIR))"; exit 1; }
	$(eval DIST_VERSION := $(shell git show HEAD:$(BRAND_QML) | $(VERSION_SED) | head -1))
	@test -n "$(DIST_VERSION)" || { echo "Version aus HEAD:$(BRAND_QML) nicht lesbar"; exit 1; }
	# Name = Paketname und Version (Plan 0.8 Nr. 132): nicht verwechselbar mit dem «Source code» von GitHub zum Tag
	$(eval DIST_NAME := alpe-shell-$(DIST_VERSION))
	rm -rf $(BUILD_ABS)/dist
	mkdir -p $(BUILD_ABS)/dist
	git archive --format=tar --prefix=$(DIST_NAME)/ HEAD | tar -C $(BUILD_ABS)/dist -xf -
	git rev-parse --short=8 HEAD > $(BUILD_ABS)/dist/$(DIST_NAME)/COMMIT
	cd $(BUILD_ABS)/dist/$(DIST_NAME)/core && $(GO) mod vendor
	# «go mod vendor» übernimmt nur Paketordner; den Text der FTL (licenses/ftl.txt) von golang/freetype legt es nicht
	# ab. Die FTL verlangt ihn unverändert bei jeder Weitergabe des Quelltexts (NOTICE).
	# Die Fassung kommt aus dem go.mod von HEAD (im entpackten Stand gelesen, nicht im Arbeitsbaum).
	dir="$$(cd $(BUILD_ABS)/dist/$(DIST_NAME)/core && $(GO) list -mod=readonly -m -f '{{.Dir}}' $(FREETYPE))"; \
		[ -n "$$dir" ] || { echo "$(FREETYPE) nicht im Modul-Cache"; exit 1; }; \
		install -Dm644 "$$dir/licenses/ftl.txt" $(BUILD_ABS)/dist/$(DIST_NAME)/$(FTL_VENDOR)
	# Ebenso APACHE-LICENSE-2.0 von sergi/go-diff (Apache-2.0 des Originals von Google; das Modul verweist im README darauf).
	dir="$$(cd $(BUILD_ABS)/dist/$(DIST_NAME)/core && $(GO) list -mod=readonly -m -f '{{.Dir}}' $(GODIFF))"; \
		[ -n "$$dir" ] || { echo "$(GODIFF) nicht im Modul-Cache"; exit 1; }; \
		install -Dm644 "$$dir/APACHE-LICENSE-2.0" $(BUILD_ABS)/dist/$(DIST_NAME)/$(GODIFF_VENDOR)
	tar -C $(BUILD_ABS)/dist --sort=name --owner=0 --group=0 --numeric-owner --mode=u+rwX,go=rX \
		--mtime=@$$(git log -1 --format=%ct HEAD) -cf - $(DIST_NAME) | gzip -n > $(BUILD_ABS)/$(DIST_NAME).tar.gz
	rm -rf $(BUILD_ABS)/dist
	@echo "Quellarchiv: $(BUILD)/$(DIST_NAME).tar.gz"

help:
	@sed -n '2,10p' Makefile
