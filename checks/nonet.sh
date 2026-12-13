#!/usr/bin/env bash
# Runs a check as the user afa-test (made by the workflow), in a new network namespace with no
# interfaces up. The code under test can neither send the hidden checks anywhere nor change them, the
# other checks or the verifier's files, which belong to the runner's user. Needs passwordless sudo
# (GitHub-hosted Ubuntu).
set -euo pipefail
exec sudo unshare --net -- sudo -u afa-test env "PATH=$PATH" HOME=/tmp/afa-test-home "$@"
