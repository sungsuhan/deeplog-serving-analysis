#!/usr/bin/env bash
# 부하 클라이언트 인스턴스(GPU 없음) 프로비저닝 — 클라이언트 분리 측정용 (2026-12-05).
#
# 본 측정은 부하 클라이언트(benchmark.py)가 서버와 같은 g4dn.xlarge(4 vCPU)에서
# 돌았다. CPU 경합이 결과에 섞였는지 확인하려고 클라이언트를 별도 인스턴스로 뺀
# 보조 측정을 한다. 이 스크립트는 그 클라이언트 인스턴스의 user-data다.
#
# 설치 항목 (setup_instance.sh에서 GPU 관련 1·2·4를 뺀 것):
#   - Docker CLI + compose 플러그인 — 데몬은 쓰지 않고 DOCKER_HOST=ssh://서버 로
#     서버의 Docker를 원격 제어한다(컨테이너 기동·종료, docker stats).
#   - python3-venv, git, AWS CLI v2
#
# 사용법: launch_ondemand_instance.sh에 EC2_USER_DATA_FILE로 넘긴다
#   (client_split_launch.sh가 처리).
set -euo pipefail

log() { echo "[setup-client] $(date -u +%H:%M:%S)  $*"; }
export DEBIAN_FRONTEND=noninteractive

log "apt update & 기본 패키지 설치"
apt-get update -y
apt-get install -y --no-install-recommends \
  ca-certificates curl gnupg lsb-release python3-venv git unzip

log "Docker CLI + compose 플러그인 설치 (데몬 미사용)"
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" \
  > /etc/apt/sources.list.d/docker.list
apt-get update -y
apt-get install -y --no-install-recommends docker-ce-cli docker-compose-plugin

log "AWS CLI v2 설치"
curl -fsSL "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o /tmp/awscliv2.zip
unzip -q /tmp/awscliv2.zip -d /tmp
/tmp/aws/install
rm -rf /tmp/awscliv2.zip /tmp/aws

log "설치 완료."
touch /var/lib/setup_instance_done
