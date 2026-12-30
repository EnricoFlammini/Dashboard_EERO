#!/usr/bin/env bash
set -euo pipefail

# Build a Fedora/RHEL/Rocky/AlmaLinux .rpm package for eero Custom Dashboard
# Requires: rpmbuild, tar

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VERSION="${VERSION:-$(sed -n 's/^__version__ *= *"\([^"]*\)"/\1/p' "${REPO_ROOT}/app/__init__.py" | head -n 1)}"
BUILD_NUM="${BUILD_NUM:-$(tr -d '[:space:]' < "${REPO_ROOT}/BUILD_NUMBER")}"
OUT_DIR="${OUT_DIR:-${REPO_ROOT}/dist}"
TOPDIR="$(mktemp -d)"

cleanup() {
  rm -rf "$TOPDIR"
}
trap cleanup EXIT

mkdir -p "${TOPDIR}"/{BUILD,RPMS,SOURCES,SPECS,SRPMS} "$OUT_DIR"

TARBALL="${TOPDIR}/SOURCES/eero-dashboard-${VERSION}.tar.gz"
tar -czf "$TARBALL" \
  --transform "s,^,eero-dashboard-${VERSION}/," \
  -C "$REPO_ROOT" \
  app requirements.txt BUILD_NUMBER changelog.md README.md LICENSE deploy/linux

cp "${REPO_ROOT}/deploy/linux/eero-dashboard.spec" "${TOPDIR}/SPECS/eero-dashboard.spec"

rpmbuild -bb \
  --define "_topdir ${TOPDIR}" \
  --define "_version ${VERSION}" \
  --define "_release ${BUILD_NUM}" \
  "${TOPDIR}/SPECS/eero-dashboard.spec"

find "${TOPDIR}/RPMS" -name '*.rpm' -exec cp {} "$OUT_DIR/" \;
echo "Built RPM package(s) in ${OUT_DIR}"
