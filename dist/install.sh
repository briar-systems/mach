#!/bin/sh
# installs the mach release binary.
#
# MACH_VERSION      version to install; defaults to the latest release. an exact version
#                   (1.2.3 or v1.2.3) installs that release. a range in mach.toml's
#                   grammar (^7, ~7.11, >=7.2, <8, clauses joined by `,`) installs the
#                   newest published release satisfying it, with the same rules as a
#                   dependency range: a pre-release only when a clause names one of the
#                   same version
# GITHUB_TOKEN      optional; sent when listing releases for a range, which lifts the
#                   GitHub API's unauthenticated rate limit (shared by CI runners)
# MACH_INSTALL_DIR  install directory; set to skip the prompt; defaults to ~/.local/bin
# MACH_MODIFY_PATH  macos only: 1 adds the install directory to PATH without asking, 0
#                   leaves PATH alone without asking
# MACH_BASE_URL     release base url override (for testing)
#
# the archive is verified against the release's SHA256SUMS before it is
# extracted; a mismatch or a missing entry installs nothing

set -eu

err() { echo "install.sh: $*" >&2; exit 1; }

# curl, trying again up to five times after an answer that may pass, as a 503. a missing file fails at once
fetch() { curl -fsSL --retry 5 "$@"; }

# the newest release tag on stdin satisfying range $1, in mach's range grammar and
# semver precedence (src/manifest/version.mach). exits 2 with a reason on a bad range
newest_satisfying() {
    awk -v range="$1" '
    function fail(m) { print "install.sh: range \"" range "\": " m > "/dev/stderr"; bad = 1; exit 2 }
    function num(t) { if (t !~ /^(0|[1-9][0-9]*)$/) return -1; return t + 0 }
    # pre-release precedence: release above its pre-releases, numeric ids below others
    function cmp_pre(a, b,    x, y, nx, ny, i, ax, ay) {
        if (a == "" && b == "") return 0
        if (a == "") return 1
        if (b == "") return -1
        nx = split(a, x, "."); ny = split(b, y, ".")
        for (i = 1; i <= nx && i <= ny; i++) {
            ax = (x[i] ~ /^[0-9]+$/); ay = (y[i] ~ /^[0-9]+$/)
            if (ax && ay) { if (x[i] + 0 != y[i] + 0) return (x[i] + 0 < y[i] + 0) ? -1 : 1 }
            else if (ax) return -1
            else if (ay) return 1
            else if (x[i] != y[i]) return (x[i] < y[i]) ? -1 : 1
        }
        if (nx == ny) return 0
        return (nx < ny) ? -1 : 1
    }
    function cmp(a1, a2, a3, ap, b1, b2, b3, bp) {
        if (a1 != b1) return (a1 < b1) ? -1 : 1
        if (a2 != b2) return (a2 < b2) ? -1 : 1
        if (a3 != b3) return (a3 < b3) ? -1 : 1
        return cmp_pre(ap, bp)
    }
    function lower(v1, v2, v3, vp, inc,    c) {
        if (lo) { c = cmp(v1, v2, v3, vp, l1, l2, l3, lp); if (c < 0 || (c == 0 && (inc || !li))) return }
        lo = 1; l1 = v1; l2 = v2; l3 = v3; lp = vp; li = inc
    }
    function upper(v1, v2, v3, vp, inc,    c) {
        if (up) { c = cmp(v1, v2, v3, vp, u1, u2, u3, up_); if (c > 0 || (c == 0 && (inc || !ui))) return }
        up = 1; u1 = v1; u2 = v2; u3 = v3; up_ = vp; ui = inc
    }
    BEGIN {
        if (range ~ /^ / || range ~ / $/) fail("a range has leading or trailing spaces")
        if (range ~ /\|/) fail("`||` is not allowed in a range, which is the intersection of its clauses separated by `,`")
        if (range ~ /,[ ]*$/) fail("a range ends with `,`")
        n = split(range, cl, ",")
        if (n > 16) fail("a range has more than 16 clauses")
        for (k = 1; k <= n; k++) {
            c = cl[k]; sub(/^ +/, "", c); sub(/ +$/, "", c)
            if (match(c, /^(\^|~|>=|<=|>|<|=)/) == 0) fail("clause " k " starts with one of ^ ~ >= > <= < =")
            op = substr(c, 1, RLENGTH); c = substr(c, RLENGTH + 1); sub(/^ +/, "", c)
            if (index(c, "+")) fail("build metadata is not allowed in a range")
            pre = ""
            if (match(c, /-/)) { pre = substr(c, RSTART + 1); c = substr(c, 1, RSTART - 1) }
            parts = split(c, p, ".")
            if (parts < 1 || parts > 3) fail("clause " k " has a malformed version")
            for (i = 1; i <= parts; i++) if (num(p[i]) < 0) fail("clause " k " has a malformed version component")
            for (i = parts + 1; i <= 3; i++) p[i] = 0
            if (pre != "") {
                if (parts != 3) fail("a pre-release needs all three version components")
                if (pre !~ /^[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*$/) fail("clause " k " has a malformed pre-release")
                named[p[1] "." p[2] "." p[3]] = 1
            }
            if (op == "=" && parts != 3) fail("`=` needs major.minor.patch")
            m = p[1] + 0; mi = p[2] + 0; pa = p[3] + 0
            if (op == "^") {
                lower(m, mi, pa, pre, 1)
                if (m > 0 || parts == 1) upper(m + 1, 0, 0, "", 0)
                else if (mi > 0 || parts == 2) upper(0, mi + 1, 0, "", 0)
                else upper(0, 0, pa + 1, "", 0)
            } else if (op == "~") {
                lower(m, mi, pa, pre, 1)
                if (parts == 1) upper(m + 1, 0, 0, "", 0); else upper(m, mi + 1, 0, "", 0)
            } else if (op == ">=") lower(m, mi, pa, pre, 1)
            else if (op == ">") lower(m, mi, pa, pre, 0)
            else if (op == "<=") upper(m, mi, pa, pre, 1)
            else if (op == "<") upper(m, mi, pa, pre, 0)
            else { lower(m, mi, pa, pre, 1); upper(m, mi, pa, pre, 1) }
        }
    }
    {
        t = $0; sub(/^v/, "", t); sub(/\+.*/, "", t)
        vp = ""
        if (match(t, /-/)) { vp = substr(t, RSTART + 1); t = substr(t, 1, RSTART - 1) }
        if (split(t, v, ".") != 3 || num(v[1]) < 0 || num(v[2]) < 0 || num(v[3]) < 0) next
        v1 = v[1] + 0; v2 = v[2] + 0; v3 = v[3] + 0
        if (vp != "" && !((v1 "." v2 "." v3) in named)) next
        if (lo) { c = cmp(v1, v2, v3, vp, l1, l2, l3, lp); if (c < 0 || (c == 0 && !li)) next }
        if (up) { c = cmp(v1, v2, v3, vp, u1, u2, u3, up_); if (c > 0 || (c == 0 && !ui)) next }
        if (best == "" || cmp(v1, v2, v3, vp, b1, b2, b3, bp) > 0) { best = $0; b1 = v1; b2 = v2; b3 = v3; bp = vp }
    }
    END { if (!bad && best != "") print best }
    '
}

# every published release tag of mach, newest first, one per line
release_tags() {
    api="https://api.github.com/repos/briar-systems/mach/releases?per_page=100"
    page=1
    while :; do
        if [ -n "${GITHUB_TOKEN:-}" ]; then
            body="$(fetch -H "Authorization: Bearer $GITHUB_TOKEN" "$api&page=$page")" || return 1
        else
            body="$(fetch "$api&page=$page")" || return 1
        fi
        tags="$(printf '%s\n' "$body" | grep -o '"tag_name": *"[^"]*"' | sed 's/.*"\([^"]*\)"$/\1/')"
        [ -n "$tags" ] || return 0
        printf '%s\n' "$tags"
        [ "$(printf '%s\n' "$tags" | wc -l)" -ge 100 ] || return 0
        page=$((page + 1))
    done
}

# see to it that directory $1 is on PATH. linux only gets a warning where it is not, as PATH
# is the user's own to arrange there. on macos with zsh this offers one line in .zshrc, and
# $2 is 1 where a question may be asked. any other shell on macos gets the line printed
offer_path() {
    case ":$PATH:" in *":$1:"*) return 0 ;; esac
    if [ "$(uname -s)" != Darwin ]; then
        printf 'warning: %s is not on your PATH\n' "$1" >&2
        return 0
    fi

    # the directory as the line writes it: under $HOME where it is, and quoted for double quotes
    case "$1" in
        "$HOME"/*) named="\$HOME$(printf '%s' "${1#"$HOME"}" | sed 's/[\\"$`]/\\&/g')" ;;
        *) named="$(printf '%s' "$1" | sed 's/[\\"$`]/\\&/g')" ;;
    esac
    shell="$(basename "${SHELL:-sh}")"
    line="export PATH=\"$named:\$PATH\""
    [ "$shell" != fish ] || line="fish_add_path \"$named\""
    printf '\n%s is not on your PATH.\n' "$1"

    if [ "$shell" = zsh ] && [ "${MACH_MODIFY_PATH:-}" != 0 ]; then
        rc="${ZDOTDIR:-$HOME}/.zshrc"
        # a line an earlier install added counts, as a terminal opened before it does not have it
        if [ -f "$rc" ] && grep -qxF "$line" "$rc"; then
            printf '%s already adds it. open a new terminal to use it.\n' "$rc"
            return 0
        fi
        answer=n
        if [ "${MACH_MODIFY_PATH:-}" = 1 ]; then
            answer=y
        elif [ "$2" = 1 ]; then
            printf 'this line at the end of %s adds it:\n\n  %s\n\nAdd it to your PATH? [Y/n]: ' "$rc" "$line"
            IFS= read -r answer < /dev/tty || answer=n
        fi
        case "$answer" in
            ''|[Yy]|[Yy][Ee][Ss])
                # a file whose last line has no newline gets one first
                last=''
                if [ -s "$rc" ] && [ -n "$(tail -c 1 "$rc")" ]; then last='
'; fi
                if printf '%s%s\n' "$last" "$line" >> "$rc"; then
                    printf 'added to %s. open a new terminal to use it.\n' "$rc"
                    return 0
                fi
                printf 'could not write %s.\n' "$rc"
                ;;
        esac
    fi
    printf "to run mach by name, add this line to your shell's startup file:\n\n  %s\n" "$line"
}

main() {
    base="${MACH_BASE_URL:-https://github.com/briar-systems/mach/releases}"

    command -v curl >/dev/null || err "curl is required"

    case "$(uname -s)-$(uname -m)" in
        Linux-x86_64) target="x86_64-linux" ;;
        Linux-aarch64|Linux-arm64) target="aarch64-linux" ;;
        Darwin-arm64|Darwin-aarch64) target="aarch64-darwin" ;;
        Darwin-x86_64) target="x86_64-darwin" ;;
        *) err "unsupported host $(uname -s)-$(uname -m); prebuilt binaries: https://github.com/briar-systems/mach/releases" ;;
    esac

    # mach magenta (0xff00ff) on a tty
    if [ -t 1 ]; then
        esc=$(printf '\033')
        c="${esc}[38;2;255;0;255m"; r="${esc}[0m"
    else
        c=''; r=''
    fi

    # resolve the version to install: a range or exact version via MACH_VERSION/$1, else the latest tag
    version="${MACH_VERSION:-${1:-}}"
    if [ -n "$version" ]; then
        case "$version" in
            [\^~\<\>=]*)
                if [ -n "${GITHUB_TOKEN:-}" ]; then hint="check that GITHUB_TOKEN is valid"; else hint="set GITHUB_TOKEN if rate limited"; fi
                tags="$(release_tags)" || err "could not list mach releases from the GitHub API to resolve $version; $hint"
                tag="$(printf '%s\n' "$tags" | newest_satisfying "$version")" || exit 1
                [ -n "$tag" ] || err "no published mach release satisfies $version"
                ;;
            v*) tag="$version" ;;
            *) tag="v$version" ;;
        esac
    else
        tag="$(curl -fsSI --retry 5 "$base/latest" | tr -d '\r' | grep -i '^location:' | sed 's|.*/tag/||')"
        [ -n "$tag" ] || err "could not resolve the latest release tag"
    fi
    version="${tag#v}"

    printf '\n%s' "$c"
    cat <<'EOF'
 \\\.                                _
  `\\\.         _ __ ___    __ _  ___| |__
     `\\\.  _   | '_ ` _ \  / _` |/ __| '_ \
     .///' (_)  | | | | | || (_| | (__| | | |
  .///'         |_| |_| |_| \__,_|\___|_| |_|
 ///'
EOF
    printf '%s' "$r"
    printf '  mach %s (%s)\n\n' "$version" "$target"

    # install directory: explicit env override wins; otherwise prompt at a terminal,
    # falling back to the default when piped or non-interactive (e.g. CI)
    ask=0
    if [ -n "${MACH_INSTALL_DIR:-}" ]; then
        dir="$MACH_INSTALL_DIR"
    else
        default="$HOME/.local/bin"
        if [ -t 1 ]; then
            printf 'install directory [%s]: ' "$default"
            ask=1
            IFS= read -r dir < /dev/tty || dir=''
        else
            dir=''
        fi
        [ -n "$dir" ] || dir="$default"
        case "$dir" in
            "~")   dir="$HOME" ;;
            "~/"*) dir="$HOME/${dir#"~/"}" ;;
        esac
    fi

    archive="mach-$version-$target.tar.gz"
    tmp="$(mktemp -d)"
    trap 'rm -rf "$tmp"' EXIT

    printf '\ndownloading %s...\n' "$archive"
    fetch -o "$tmp/$archive" "$base/download/$tag/$archive"
    fetch -o "$tmp/SHA256SUMS" "$base/download/$tag/SHA256SUMS" || err "could not download SHA256SUMS for $tag"

    printf 'verifying %s...\n' "$archive"
    want="$(awk -v f="$archive" '$2 == f || $2 == "*" f { print $1; exit }' "$tmp/SHA256SUMS")"
    [ -n "$want" ] || err "SHA256SUMS for $tag has no entry for $archive"
    if command -v sha256sum >/dev/null; then
        got="$(sha256sum "$tmp/$archive" | awk '{ print $1 }')"
    elif command -v shasum >/dev/null; then
        got="$(shasum -a 256 "$tmp/$archive" | awk '{ print $1 }')"
    else
        err "sha256sum or shasum is required to verify $archive"
    fi
    [ "$got" = "$want" ] || err "checksum mismatch for $archive: SHA256SUMS lists $want, the download is $got"

    printf 'extracting %s...\n' "$archive"
    tar -xzf "$tmp/$archive" -C "$tmp" mach
    mkdir -p "$dir"
    install -m 755 "$tmp/mach" "$dir/mach"
    printf '\ninstalled mach %s to %s\n' "$version" "$dir/mach"
    offer_path "$(cd "$dir" && pwd)" "$ask"
}

main "$@"
