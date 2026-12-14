#!/usr/bin/env bash
# vuse.sh [out]: writes vuse.bundle (repository vuse, requiring vlib) beside this script or to out, which steps reads.
# v0.1.0 requires vlib ^0.1.0, v0.2.0 vlib ^0.2.0 and v0.3.0 vlib ^0.1.0 again. each names vlib at a
# source no step reads, which the root's own declaration of vlib replaces
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out=${1:-$here/vuse.bundle}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
# fixed identity and dates, so the commit ids stay the same
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
export GIT_AUTHOR_DATE='1795309889 -0500' GIT_COMMITTER_DATE='1795309889 -0500'
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1

release() {
    cat > mach.toml <<EOF2
[project]
id      = "vuse"
version = "$1"
mach    = "^8"
src     = "src"
work    = "out/{target.name}/{profile.name}"

[artifact.vuse]
kind    = "static"
entry   = "lib/vuse.mach"
out     = "{project.work}/lib/libvuse{artifact.suffix}"
targets = ["*"]

[profile.debug]
optimize = false
debug    = true
simd     = "scalarize"

[dep.vlib]
git     = "file:///nowhere/vlib.git"
version = "$2"
EOF2
    printf '# a value the project exports\npub fun value() i64 {\n    ret 1;\n}\n' > src/lib/vuse.mach
    git add -A
    git commit -q -m "vuse $1"
    git tag "v$1"
}

git init -q -b main
mkdir -p src/lib
release 0.1.0 '^0.1.0'
release 0.2.0 '^0.2.0'
release 0.3.0 '^0.1.0'
git bundle create -q "$out" --all
