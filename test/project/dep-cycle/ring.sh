#!/usr/bin/env bash
# ring.sh [out]: writes ring.bundle (repository ring) beside this script or to out, which steps reads.
# v0.1.0 has no dependencies and v0.2.0 requires app, the root the steps add it to, at a source
# nothing reads
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out=${1:-$here/ring.bundle}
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
id      = "ring"
version = "$1"
mach    = "^8"
src     = "src"
work    = "out/{target.name}/{profile.name}"

[artifact.ring]
kind    = "static"
entry   = "lib/ring.mach"
out     = "{project.work}/lib/libring{artifact.suffix}"
targets = ["*"]

[profile.debug]
optimize = false
debug    = true
simd     = "scalarize"
EOF2
    if [ -n "$2" ]; then
        printf '\n[dep.app]\ngit     = "file:///nowhere/app.git"\nversion = "%s"\n' "$2" >> mach.toml
    fi
    printf '# a value the project exports\npub fun value() i64 {\n    ret 1;\n}\n' > src/lib/ring.mach
    git add -A
    git commit -q -m "ring $1"
    git tag "v$1"
}

git init -q -b main
mkdir -p src/lib
release 0.1.0 ''
release 0.2.0 '^0.1.0'
git bundle create -q "$out" --all
