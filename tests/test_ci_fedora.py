#!/usr/bin/env python3
"""Alpe: der CI-Job «fedora» in .github/workflows/tests.yml (Nachtlauf vom 07.12.2026, Teil 3; Plan 0.8 Nr. 155 (9),
Abschnitt 10: «Spec mit rpmbuild in fedora:latest»).

    python3 tests/test_ci_fedora.py

Der Job läuft nur auf GitHub; hier wird die Datei geprüft – wie der Job arch-paket in tests/test_pkgbuild.py ohne
YAML-Parser (in der CI nicht installiert): der Block des Jobs bis zum nächsten. Ist PyYAML da, prüft der Test zusätzlich,
dass die Datei als YAML lesbar ist und der Job dort die erwarteten Schlüssel hat.
"""
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


def ohne_kommentar(block):
    return "\n".join(re.sub(r"(^|\s)#.*$", "", z) for z in block.splitlines())


workflow = open(os.path.join(REPO, ".github", "workflows", "tests.yml"), encoding="utf-8").read()
job = re.search(r"^  fedora:\n(.*?)(?=^  \S|\Z)", workflow, re.M | re.S)
check(job is not None, "CI: eigener Job «fedora»")
text = ohne_kommentar(job.group(1)) if job else ""
check(re.search(r"^    container: fedora:latest$", text, re.M) is not None, "Job läuft im Container fedora:latest")
check(re.search(r"^    runs-on: ubuntu-latest$", text, re.M) is not None, "Job läuft auf ubuntu-latest (x86_64)")
check(re.search(r"^    timeout-minutes: \d+$", text, re.M) is not None, "Job mit Zeitgrenze")
check(re.search(r"^    permissions:\n      contents: read$", text, re.M) is not None
      and re.search(r"uses: actions/checkout@v\d+\n\s+with:\n\s+persist-credentials: false", text) is not None,
      "Job: Token nur lesend und nicht im Arbeitsbaum")
check(re.search(r"^permissions:\n  contents: read$", workflow, re.M) is not None, "Workflow: Token nur lesend (0.8 Nr. 137)")
# tools/test.sh als eigener Benutzer, nie als root (sonst wären Prüfungen auf unlesbare Dateien wirkungslos)
test_zeilen = [z.strip() for z in text.splitlines() if "tools/test.sh" in z]
check(len(test_zeilen) == 1 and re.match(r"sudo -u (\w+) .*bash tools/test\.sh$", test_zeilen[0]) is not None,
      "tools/test.sh läuft genau einmal, als eigener Benutzer (sudo -u)", test_zeilen)
benutzer = re.match(r"sudo -u (\w+)", test_zeilen[0]).group(1) if test_zeilen and test_zeilen[0].startswith("sudo -u") else ""
check(bool(benutzer) and re.search(r"useradd -m %s\b" % re.escape(benutzer), text) is not None
      and re.search(r"chown -R %s: \"\$GITHUB_WORKSPACE\"" % re.escape(benutzer), text) is not None,
      "der Benutzer wird angelegt und bekommt den Arbeitsbaum", benutzer)
schritt_test = [s for s in re.split(r"\n(?=      - )", text) if "tools/test.sh" in s]
check(schritt_test and "QT_QPA_PLATFORM: offscreen" in schritt_test[0] and "ALPE_SKIP_GO" not in text
      and "--preserve-env=QT_QPA_PLATFORM" in schritt_test[0],
      "tools/test.sh mit QT_QPA_PLATFORM=offscreen (über sudo weitergegeben), ohne ALPE_SKIP_GO – die Go-Tests laufen "
      "hier mit (ALPE_SKIP_GO nur im Job «tests», Nr. 137)", schritt_test)
for paket in ("python3-pyside6", "python3-h5py", "python3-numpy", "nodejs", "golang", "git", "make", "sudo",
              "rpm-build", "rpmlint"):
    check(re.search(r"dnf -y install[^\n]*(?:\\\n[^\n]*)*\b%s\b" % re.escape(paket), text) is not None,
          "Werkzeug %s wird installiert" % paket)
# Paket: aus dem Archiv von make dist, rpmbuild als eigener Benutzer, rpmlint mit der rpmlintrc des Pakets
check(re.search(r"sudo -u %s make dist BUILD=/tmp/alpe-dist" % re.escape(benutzer or "x"), text) is not None,
      "Quellarchiv mit make dist (als eigener Benutzer)")
check("dnf -y builddep packaging/fedora/alpe-shell.spec" in text, "Abhängigkeiten für den Bau aus der Spec (dnf builddep)")
check("cp /tmp/alpe-dist/alpe-shell-*.tar.gz /tmp/rpmbuild/SOURCES/" in text, "das Archiv von make dist liegt in SOURCES")
check(re.search(r"sudo -u %s rpmbuild -ba --define \"_topdir /tmp/rpmbuild\" packaging/fedora/alpe-shell\.spec"
                % re.escape(benutzer or "x"), text) is not None and "--nocheck" not in text and "--nodeps" not in text,
      "rpmbuild -ba als eigener Benutzer, mit %check, ohne --nodeps")
check(re.search(r"rpmlint -r packaging/fedora/alpe-shell\.rpmlintrc packaging/fedora/alpe-shell\.spec \\\n\s+"
                r"/tmp/rpmbuild/SRPMS/alpe-shell-\*\.src\.rpm /tmp/rpmbuild/RPMS/\*/alpe-shell-\*\.rpm", text) is not None,
      "rpmlint -r mit der rpmlintrc des Pakets über Spec, SRPM und RPM (packaging/fedora/LIESMICH.md)")
check(text.index("tools/test.sh") < text.index("make dist") < text.index("rpmbuild -ba") < text.index("rpmlint -r"),
      "Reihenfolge: Tests, Quellarchiv, Paket, rpmlint")
# Die Prüfungen in tests/test_makefile.py und tests/test_testsh.py zählen Schritte über alle Jobs: der Job darf weder
# tests/test_makefile.py noch tests/test_version.py noch go test aufrufen und kein setup-go benutzen
check("tests/test_makefile.py" not in text and "tests/test_version.py" not in text and "go test" not in text
      and "actions/setup-go" not in text,
      "der Job ruft weder test_makefile.py, test_version.py noch go test auf und benutzt kein setup-go")
check("packaging/fedora/" in text and not re.search(r"(sed -i|>\s*packaging/)", text),
      "der Job ändert nichts unter packaging/fedora/")

try:
    import yaml  # noqa: E402
except ImportError:
    print("PyYAML fehlt – Lesbarkeit als YAML nicht geprüft")
else:
    daten = yaml.safe_load(workflow)
    fed = (daten.get("jobs") or {}).get("fedora") or {}
    check(fed.get("container") == "fedora:latest" and isinstance(fed.get("steps"), list) and len(fed["steps"]) >= 6
          and all(isinstance(s, dict) and ("run" in s or "uses" in s) for s in fed["steps"]),
          "YAML lesbar; Job fedora mit Container und mindestens sechs Schritten, jeder mit run oder uses")

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
