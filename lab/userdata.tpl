#!/bin/bash
# __MODE__ = stock (install everything) | baked (toolchain + runner already in the image)
set -e
echo "boot_userdata $(date +%s.%N)" >> /root/t.log
export HOME=/root RUNNER_ALLOW_RUNASROOT=1
if [ "__MODE__" = stock ]; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -q && apt-get install -yq build-essential pkg-config curl git >/dev/null
  curl -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal --default-toolchain 1.88.0 >/dev/null
  mkdir -p /opt/runner && cd /opt/runner
  curl -sSL https://github.com/actions/runner/releases/download/v__RV__/actions-runner-linux-x64-__RV__.tar.gz | tar xz
  echo "tools_ready $(date +%s.%N)" >> /root/t.log
fi
. /root/.cargo/env
cd /opt/runner
echo "runner_start $(date +%s.%N)" >> /root/t.log
./run.sh --jitconfig __JIT__ >> /root/runner.log 2>&1
echo "runner_exit $(date +%s.%N)" >> /root/t.log
