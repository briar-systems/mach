#!/usr/bin/env bash
# vlib.sh [out]: writes vlib.bundle (repository vlib) beside this script or to out, which steps reads.
# its releases: v0.1.0 states `mach = "^6"`, v0.2.0, v0.2.1 and v0.3.0 state `mach = "^8"`, and
# v0.4.0 states the version 0.3.9, which its tag does not name. each declares every host's target, so
# one of them is the host's wherever the corpus runs
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out=${1:-$here/vlib.bundle}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
# fixed identity and dates, so the commit ids and the date every release shows stay the same
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
export GIT_AUTHOR_DATE='1795309889 -0500' GIT_COMMITTER_DATE='1795309889 -0500'
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1

manifest() {
    cat > mach.toml <<TOML
[project]
id      = "vlib"
version = "$1"
mach    = "$2"
src     = "src"
work    = "out/{target.name}/{profile.name}"

[target.linux-x86_64]
arch = "x86_64"
sys  = "linux"
abi  = "sysv64"

[target.linux-aarch64]
arch = "aarch64"
sys  = "linux"
abi  = "aapcs64"

[target.darwin-x86_64]
arch = "x86_64"
sys  = "darwin"
env  = "macos"
abi  = "sysv64"

[target.darwin-aarch64]
arch = "aarch64"
sys  = "darwin"
env  = "macos"
abi  = "darwinpcs"

[target.windows-x86_64]
arch = "x86_64"
sys  = "windows"
env  = "msvc"
abi  = "win64"

[target.windows-aarch64]
arch = "aarch64"
sys  = "windows"
env  = "msvc"
abi  = "aapcs64win"

[artifact.vlib]
kind    = "static"
entry   = "lib/vlib.mach"
out     = "{project.work}/lib/libvlib{artifact.suffix}"
targets = ["*"]

[profile.debug]
optimize = false
debug    = true
simd     = "scalarize"
TOML
    printf '# a value the project exports\npub fun value() i64 {\n    ret %s;\n}\n' "$3" > src/lib/vlib.mach
}

release() {
    manifest "$2" "$3" "$4"
    git add -A
    git commit -q -m "vlib $1"
    git tag "v$1"
}

git init -q -b main
mkdir -p src/lib
release 0.1.0 0.1.0 '^6' 1
release 0.2.0 0.2.0 '^8' 2
release 0.2.1 0.2.1 '^8' 3
release 0.3.0 0.3.0 '^8' 4
release 0.4.0 0.3.9 '^8' 5
git bundle create -q "$out" --all
