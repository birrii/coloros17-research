#!/bin/bash
set -u
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
export JAVA_OPTS="-Xmx4g"
cd /workspace/analysis-out/phase-05-6b
setsid nohup /workspace/project/magiskboot/tools/jadx-1.5.7/bin/jadx -j 2 --no-res -d jadx/oplus-services /workspace/project/magiskboot/dump/framework/oplus-services.jar > logs/jadx_osvc.log 2>&1 < /dev/null &
echo started
