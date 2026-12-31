#!/bin/bash
set -u
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
export JAVA_OPTS="-Xmx3g"
OUT=/workspace/analysis-out/phase-05-6b
cd "$OUT"
setsid nohup /workspace/project/magiskboot/tools/jadx-1.5.7/bin/jadx -j 2 --no-res -d jadx/oplus-framework /workspace/project/magiskboot/dump/framework/oplus-framework.jar > logs/jadx_oplusfw.log 2>&1 < /dev/null &
echo started
