"""Offline checks for alpe's Markdown, issue forms and Arch installation guides.

Use Python 3.10+ from a checkout or source archive. The link reader covers the
inline links, ATX headings and HTML pictures used here. It covers a subset of Markdown.
No builds, external requests or execution of examples or package recipes.
"""

from collections import Counter
from dataclasses import dataclass, field
from html import unescape
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import shlex
import sys
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PAIRS = ("README", "PRIVACY", "docs/installation", "docs/diagnose", "docs/entwicklung")
FORMS = ".github/ISSUE_TEMPLATE"
VERSION = re.compile(r"(?<![\w.])\d+\.\d+\.\d+(?:-rc\.\d+)?\b")
LINK = re.compile(r'(!?)\[([^\]\n]*)\]\((<[^>\n]*>|[^\s)]*)(?:\s+"[^"\n]*")?\)')
PRIVATE = re.compile(
    r"/(?:home|Users)/[^/\s]+|[A-Z]:\\Users\\[^\\\s]+"
    r"|[\w.+-]+@[\w.-]+\.[a-z]{2,}|https?://[^/\s]+@"
    r"|-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"
    r"|\b(?:gh[pousr]_[a-z0-9]{20,}|github_pat_[a-z0-9_]{25,})",
    re.IGNORECASE,
)


@dataclass
class Page:
    text: str
    targets: list[tuple[int, str, str]] = field(default_factory=list)
    anchors: set[str] = field(default_factory=set)
    commands: list[list[str]] = field(default_factory=list)


class Pictures(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.page = page

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        line = self.getpos()[0]
        if values.get("id"):
            self.page.anchors.add(values["id"])
        if tag == "a" and "href" in values:
            self.page.targets.append((line, values["href"] or "", "link"))
        if tag == "img":
            kind = "image" if (values.get("alt") or "").strip() else "no-alt"
            self.page.targets.append((line, values.get("src") or "", kind))
        if tag in ("source", "img") and "srcset" in values:
            for part in (values["srcset"] or "").split(","):
                self.page.targets.append((line, part.strip().split(" ")[0], "image"))


def parse(text):
    """Keep example code out of link checks, retain shell blocks for comparison."""
    page = Page(text)
    html = Pictures(page)
    fence = ""
    shell = False
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{%d,}" % len(fence) + r"\s*", line):
                fence = ""
            elif shell:
                page.commands[-1].append(line)
            html.feed("\n")
            continue
        start = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if start:
            fence = start[1]
            shell = start[2].strip() in {"sh", "bash", "fish", "shell"}
            if shell:
                page.commands.append([])
            html.feed("\n")
            continue
        heading = re.match(r"^ {0,3}#{1,6}\s+(.+)", line)
        if heading:
            title = LINK.sub(r"\2", heading[1].strip())
            base = re.sub(r"[^\w -]", "", unescape(title).lower()).replace(" ", "-")
            slug = base
            n = 0
            while slug in page.anchors:
                n += 1
                slug = f"{base}-{n}"
            page.anchors.add(slug)
        line = re.sub(r"`[^`\n]+`", "code", line)
        for match in LINK.finditer(line):
            image, label, target = match.groups()
            kind = "link" if not image else "image" if label.strip() else "no-alt"
            page.targets.append((number, unescape(target.strip("<>")), kind))
        html.feed(line + "\n")
    html.close()
    return page


def documents(root):
    """Also work without a Git index. Skip generated sources and build output."""
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in {"vendor", "build", "dist", "node_modules"}
                         and (not d.startswith(".") or d == ".github"))
        for name in sorted(files):
            path = (Path(folder) / name).relative_to(root)
            if path.suffix == ".md" or (str(path.parent) == FORMS and path.suffix in {".yml", ".yaml"}):
                yield path.as_posix()


def valid_image(path):
    if not path.is_file() or path.stat().st_size == 0:
        return False
    if path.suffix.lower() == ".webp":
        with path.open("rb") as stream:
            header = stream.read(16)
        return (header[:4] == b"RIFF" and header[8:12] == b"WEBP"
                and header[12:] in (b"VP8 ", b"VP8L", b"VP8X")
                and int.from_bytes(header[4:8], "little") + 8 == path.stat().st_size)
    return True


def check_target(root, pages, name, target, kind):
    if kind == "no-alt":
        return "missing alternative text"
    if not target:
        return "empty target"
    url = urlsplit(target)
    path = unquote(url.path)
    if url.scheme or url.netloc:
        if url.scheme != "https" or not url.hostname or url.username is not None:
            return "invalid or non-HTTPS destination"
        # Absolute links in issue forms should work with the proposed files on main.
        prefix = "/alpe-shell/alpe/blob/main/"
        if url.hostname != "github.com" or not path.startswith(prefix):
            return None
        dest = root / path[len(prefix):]
    else:
        if path.startswith("/") or "\\" in path:
            return "use a repository-relative path"
        dest = root / name
        if path:
            dest = dest.parent / path
    dest = dest.resolve()
    if not dest.is_relative_to(root):
        return "target outside the project"
    if ".git" in dest.relative_to(root).parts:
        return "link into Git metadata"
    if not dest.exists():
        return "missing local target"
    if kind == "image" and not valid_image(dest):
        return "missing or invalid image"
    if url.fragment and dest.suffix == ".md":
        other = pages.get(dest.relative_to(root).as_posix())
        if not other or unquote(url.fragment) not in other.anchors:
            return "unknown heading"
    return None


def check_pair(de, en):
    def targets(page):
        # Translated headings have different IDs. Each link was checked on its own.
        return Counter((target.split("#", 1)[0].replace(".en.md", ".md").replace("/en/", "/de/"), kind)
                       for _, target, kind in page.targets)

    def inline(page):
        return Counter(re.findall(r"`((?:/usr/bin/)?alpe(?:-dienst)? [^`\n]+)`", page.text))

    if targets(de) != targets(en):
        yield "link or image sets differ"
    if de.commands != en.commands or inline(de) != inline(en):
        yield "command examples differ"


def installation(page, version, package, dependencies):
    archive = f"alpe-shell-{version}.tar.gz"
    commands = [line for block in page.commands for line in block]
    for filename, use in ((package, f"sudo pacman -U ./{package}"), (archive, "makepkg --syncdeps --install")):
        checks = [i for i, cmd in enumerate(commands)
                  if filename in cmd and "sha256sum --check" in cmd and "SHA256SUMS" in cmd
                  and "--ignore-missing" not in cmd]
        if not checks or use not in commands or checks[0] >= commands.index(use):
            yield f"check {filename} before installing"
    if not any(cmd.startswith(f"git clone --branch v{version} ") for cmd in commands):
        yield "source build uses the wrong release tag"
    if f"cp build/{archive} packaging/arch/" not in commands:
        yield "missing source archive in the Arch build directory"
    for filename in re.findall(r"alpe-shell-[0-9][\w.-]*\.(?:tar\.gz|pkg\.tar\.zst)\b", page.text):
        if filename not in (archive, package):
            yield "unexpected release file name"
            break
    for dep in dependencies:
        if f"`{dep}`" not in page.text:
            yield f"missing prerequisite {dep}"
    for before, after in (
        (f"sudo pacman -U ./{package}", "alpe restart"),
        ("alpe einrichten --check", "alpe einrichten"),
        ("alpe einrichten", "alpe kde ein --jetzt"),
        ("alpe entfernen --check", "alpe entfernen"),
        ("alpe entfernen", "pacman -R --print alpe-shell"),
        ("pacman -R --print alpe-shell", "sudo pacman -R alpe-shell"),
    ):
        if before not in commands or after not in commands or commands.index(before) >= commands.index(after):
            yield f"expected {before} before {after}"
    for command in ("alpe kde aus --jetzt", "makepkg --syncdeps --install"):
        if command not in commands:
            yield f"missing {command}"
    # Public upgrades start with the release candidates. Check prose and links as well as commands.
    if re.search(r"\bumzug\b|\b(?:alpe|von|from|upgrade|migration)\W+v?1\.0\b|(?:wechsel-von|moving-from)-alpe-10\b",
                 unescape(unquote(page.text)), re.I):
        yield "unexpected legacy migration in the installation guide"


def release_links(page, name, version):
    """Current downloads and build recipes must refer to the same tag."""
    prefix = "https://github.com/alpe-shell/alpe/releases/tag/v"
    tag = prefix + version
    links = [target for _, target, _ in page.targets]
    if name.startswith(("README", "docs/installation")) or name == "docs/geraete.md":
        # Later, the upgrade section may link to notes about previous releases.
        end = len(page.text.splitlines())
        if name.startswith("docs/installation"):
            end = len(page.text.partition("git clone --branch ")[0].splitlines())
        downloads = [url for line, url, _ in page.targets if line <= end and url.startswith(prefix)]
        if tag not in downloads:
            yield "missing current release link"
        if any(url != tag for url in downloads):
            yield "mixed download versions"
    if name.startswith("docs/installation"):
        recipe = f"https://raw.githubusercontent.com/alpe-shell/alpe/v{version}/packaging/arch/PKGBUILD"
        recipes = [url for url in links if url.endswith("/packaging/arch/PKGBUILD") and "://" in url]
        if recipes != [recipe]:
            yield "use the build recipe from the release tag"
    if name.startswith("docs/entwicklung") and f"`v{version}`" not in page.text:
        yield "missing source tag"
    if name.startswith("README") and "-rc." not in version:
        intro = page.text.split("\n## ", 1)[0]
        if re.search(r"\b(?:release candidate|Vorabversion|rc[. ]?\d+)\b", intro, re.I):
            yield "release candidate label in stable introduction or image text"


def release(root, pages):
    brand = (root / "shell/Common/Brand.qml").read_text(encoding="utf-8")
    recipe = (root / "packaging/arch/PKGBUILD").read_text(encoding="utf-8")
    source = re.search(r'property string version: "([^"]+)"', brand)
    revision = re.search(r"^pkgrel=([0-9.]+)$", recipe, re.M)
    required = re.search(r"^depends=\(([^)]*)\)", recipe, re.M)
    if not source or not VERSION.fullmatch(source[1]) or not revision or not required or not required[1].strip():
        yield "cannot read version, package revision or dependencies"
        return
    version = source[1]
    if re.findall(r"^_fassung=(.*)$", recipe, re.M) != [version]:
        yield "PKGBUILD and Brand.qml disagree"
    deps = [re.split(r"[><=]", item)[0] for item in shlex.split(required[1])]
    package = f"alpe-shell-{version.replace('-rc.', 'rc')}-{revision[1]}-x86_64.pkg.tar.zst"

    # Allow historical versions in the changelog, test notes and screenshot credits.
    versioned = ["CHANGELOG.md", "SECURITY.md", "docs/geraete.md", "docs/bekannte-grenzen.md",
                 "docs/nach-qt-update.md", f"{FORMS}/bug_report.yml"]
    for stem in PAIRS:
        versioned.extend([stem + ".md", stem + ".en.md"])
    for name in versioned:
        if name not in pages:
            yield f"{name}: missing versioned document"
            continue
        page = pages[name]
        first = VERSION.search(page.text)
        if not first or first[0] != version:
            yield f"{name}: expected current version {version} first"
        for issue in release_links(page, name, version):
            yield f"{name}: {issue}"
        if name == "CHANGELOG.md":
            for language in ("Deutsch", "English"):
                section = page.text.partition(f"\n## {language}\n")[2].split("\n## ", 1)[0]
                heading = re.search(r"^### (\S+)", section, re.M)
                if not heading or heading[1] != version:
                    yield f"{name}: expected {version} as first entry in {language}"
        if name.startswith("docs/installation"):
            expected = f"alpe-shell {version.replace('-rc.', 'rc')}-{revision[1]}"
            if f"`{expected}`" not in page.text:
                yield f"{name}: wrong installed package version"
            for issue in installation(page, version, package, deps):
                yield f"{name}: {issue}"


def check(root):
    root = root.resolve()
    errors = []
    pages = {}
    for name in documents(root):
        path = root / name
        if path.is_symlink():
            errors.append(f"{name}: document is a symlink")
            continue
        text = path.read_text(encoding="utf-8")
        pages[name] = parse(text)
        for line, value in enumerate(text.splitlines(), 1):
            if PRIVATE.search(unescape(unquote(value))):
                errors.append(f"{name}:{line}: possible personal data or credential (content omitted)")
    for name, page in pages.items():
        for line, target, kind in page.targets:
            try:
                problem = check_target(root, pages, name, target, kind)
            except (OSError, ValueError, RuntimeError):
                problem = "invalid target"
            if problem:
                errors.append(f"{name}:{line}: {problem}")
    for stem in PAIRS:
        de, en = stem + ".md", stem + ".en.md"
        if de not in pages or en not in pages:
            errors.append(f"{stem}: missing German or English document")
            continue
        errors.extend(f"{stem}: {issue}" for issue in check_pair(pages[de], pages[en]))
        if stem == "README":
            for name, wrong in ((de, "/en/"), (en, "/de/")):
                images = [url for _, url, kind in pages[name].targets if kind == "image"]
                if not images or any(wrong in image for image in images):
                    errors.append(f"{name}: missing illustrations or wrong language")
    for name in ("docs/entwicklung.md", "docs/entwicklung.en.md"):
        if name not in pages:
            continue
        examples = "\n".join(line for block in pages[name].commands for line in block)
        for path in re.findall(r" ((?:tools|shell/tests|tests)/[\w./-]+)", examples):
            if ".." in Path(path).parts or not (root / path).is_file():
                errors.append(f"{name}: check the test command's file name")
    for name in ("CONTRIBUTING.md", f"{FORMS}/feature_request.yml"):
        if name not in pages:
            errors.append(f"{name}: missing document")
    errors.extend(release(root, pages))
    return errors, len(pages)


if __name__ == "__main__":
    try:
        failures, count = check(ROOT)
    except (OSError, UnicodeError, ValueError) as error:
        sys.exit(f"Cannot read project files ({type(error).__name__}).")
    if failures:
        sys.exit("\n".join(failures))
    print(f"OK · {count} documents · local links, images, language pairs, privacy patterns and release checks")
