#!/usr/bin/env bash
# 클라이언트 분리 측정 준비 (2026-12-05) — 로컬(랩탑)에서 실행.
#
# 전제: GPU 서버는 one_shot_launch.sh로 이미 "벤치마크 직전 상태"까지 준비돼 있다
#       (이미지 빌드·BentoML 등록·Triton 저장소 완료).
#
# 이 스크립트가 하는 일:
#   1. 보안그룹에 "같은 그룹 안의 인스턴스끼리" 서빙·ssh 포트 허용 규칙 추가(멱등)
#   2. 부하 클라이언트 인스턴스 기동(기본 c6i.xlarge, 서버와 같은 서브넷 = 같은 AZ)
#   3. 클라이언트 프로비저닝(setup_client.sh) 완료 대기
#   4. 클라이언트 → 서버 ssh 연결 구성: 클라이언트에서 새 키를 만들고 공개키만 서버에
#      등록한다(로컬 .pem 개인키는 어디에도 복사하지 않음). ~/.ssh/config에 별칭
#      deeplog-server(서버 사설 IP)를 둔다.
#   5. 클라이언트에 레포 clone + venv + 요청용 test.npy(S3)만 내려받기
#   6. 원격 Docker(DOCKER_HOST=ssh://deeplog-server)·원격 nvidia-smi 동작 확인
#
# 의도적으로 하지 않는 것: run_benchmark.sh 실행(one_shot_launch.sh와 같은 원칙).
#
# 필수 환경변수:
#   SERVER_INSTANCE_ID   one_shot_launch.sh가 띄운 GPU 서버 인스턴스 ID
#   EC2_SUBNET_ID, EC2_SECURITY_GROUP_ID, EC2_KEY_NAME, EC2_SSH_KEY_PATH, DEEPLOG_S3_BUCKET
# 선택: AWS_REGION, CLIENT_INSTANCE_TYPE(기본 c6i.xlarge), GITHUB_REPO, GIT_REF
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

: "${SERVER_INSTANCE_ID:?SERVER_INSTANCE_ID 환경변수를 설정하세요}"
: "${EC2_SUBNET_ID:?}"; : "${EC2_SECURITY_GROUP_ID:?}"; : "${EC2_KEY_NAME:?}"
: "${EC2_SSH_KEY_PATH:?}"; : "${DEEPLOG_S3_BUCKET:?}"

REGION="${AWS_REGION:-ap-northeast-2}"
CLIENT_INSTANCE_TYPE="${CLIENT_INSTANCE_TYPE:-c6i.xlarge}"
GITHUB_REPO="${GITHUB_REPO:-https://github.com/sungsuhan/deeplog-serving-analysis.git}"
GIT_REF="${GIT_REF:-main}"
SSH_READY_TIMEOUT_S="${SSH_READY_TIMEOUT_S:-900}"
SERVICE_PORTS=(22 3000 8000 8001 8002)

step() { echo ""; echo "════════ $* ════════"; }
SSH_OPTS=(-i "$EC2_SSH_KEY_PATH" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=5)

SERVER_PUBLIC_IP="$(aws ec2 describe-instances --region "$REGION" --instance-ids "$SERVER_INSTANCE_ID" \
  --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)"
SERVER_PRIVATE_IP="$(aws ec2 describe-instances --region "$REGION" --instance-ids "$SERVER_INSTANCE_ID" \
  --query 'Reservations[0].Instances[0].PrivateIpAddress' --output text)"
echo "[client-split] server=$SERVER_INSTANCE_ID  public=$SERVER_PUBLIC_IP  private=$SERVER_PRIVATE_IP"

# ── 1. 보안그룹: 같은 그룹 내부 통신 허용 ─────────────────────────────────────
# update_sg_ip.sh는 CIDR 규칙만 갈아끼우므로 이 그룹 참조 규칙은 건드리지 않는다.
step "1/6  보안그룹 내부 통신 허용 (${SERVICE_PORTS[*]})"
for port in "${SERVICE_PORTS[@]}"; do
  if out="$(aws ec2 authorize-security-group-ingress --region "$REGION" \
      --group-id "$EC2_SECURITY_GROUP_ID" --protocol tcp --port "$port" \
      --source-group "$EC2_SECURITY_GROUP_ID" 2>&1)"; then
    echo "  tcp/$port : 그룹 내부 허용 추가"
  elif grep -q "InvalidPermission.Duplicate" <<< "$out"; then
    echo "  tcp/$port : 이미 허용됨"
  else
    echo "[FAIL] $out"; exit 1
  fi
done

# ── 2. 클라이언트 인스턴스 기동 ────────────────────────────────────────────────
step "2/6  부하 클라이언트 기동 ($CLIENT_INSTANCE_TYPE)"
LAUNCH_LOG="$(mktemp)"
AWS_REGION="$REGION" EC2_INSTANCE_TYPE="$CLIENT_INSTANCE_TYPE" EC2_VOLUME_SIZE_GB=30 \
  EC2_USER_DATA_FILE="$SCRIPT_DIR/setup_client.sh" \
  EC2_SUBNET_ID="$EC2_SUBNET_ID" EC2_SECURITY_GROUP_ID="$EC2_SECURITY_GROUP_ID" EC2_KEY_NAME="$EC2_KEY_NAME" \
  bash "$SCRIPT_DIR/launch_ondemand_instance.sh" | tee "$LAUNCH_LOG"
CLIENT_IP="$(grep -oE 'Public IP\s*:\s*[0-9.]+' "$LAUNCH_LOG" | grep -oE '[0-9.]+$' | tail -1)"
CLIENT_ID="$(grep -oE '인스턴스 ID\s*:\s*i-[a-z0-9]+' "$LAUNCH_LOG" | awk '{print $NF}' | tail -1)"
[[ -n "$CLIENT_IP" && -n "$CLIENT_ID" ]] || { echo "[FAIL] 클라이언트 IP/ID를 못 찾음 — $LAUNCH_LOG"; exit 1; }
echo "[client-split] client=$CLIENT_ID  ip=$CLIENT_IP"
client() { ssh "${SSH_OPTS[@]}" "ubuntu@$CLIENT_IP" "$@"; }
server() { ssh "${SSH_OPTS[@]}" "ubuntu@$SERVER_PUBLIC_IP" "$@"; }

# ── 3. 프로비저닝 대기 ─────────────────────────────────────────────────────────
step "3/6  클라이언트 프로비저닝 대기"
waited=0
until client "test -f /var/lib/setup_instance_done" 2>/dev/null; do
  sleep 15; waited=$((waited + 15)); echo "  대기 중... ${waited}s"
  (( waited < SSH_READY_TIMEOUT_S )) || { echo "[FAIL] 프로비저닝 타임아웃"; exit 1; }
done

# ── 4. 클라이언트 → 서버 ssh ──────────────────────────────────────────────────
step "4/6  클라이언트 → 서버 ssh 구성 (새 키, 공개키만 서버에 등록)"
client "test -f ~/.ssh/id_ed25519 || ssh-keygen -q -t ed25519 -N '' -f ~/.ssh/id_ed25519 -C deeplog-bench-client"
PUBKEY="$(client 'cat ~/.ssh/id_ed25519.pub')"
server "grep -qxF '$PUBKEY' ~/.ssh/authorized_keys || echo '$PUBKEY' >> ~/.ssh/authorized_keys"
client "cat > ~/.ssh/config <<EOF
Host deeplog-server
  HostName $SERVER_PRIVATE_IP
  User ubuntu
  IdentityFile ~/.ssh/id_ed25519
  StrictHostKeyChecking accept-new
  # DOCKER_HOST=ssh로 docker stats가 1초마다 원격 호출되므로 연결을 재사용한다
  ControlMaster auto
  ControlPath ~/.ssh/cm-%r@%h:%p
  ControlPersist 10m
EOF
chmod 600 ~/.ssh/config"
client "ssh -o BatchMode=yes deeplog-server hostname" >/dev/null
echo "[client-split] 클라이언트 → 서버($SERVER_PRIVATE_IP) ssh 확인"

# ── 5. 레포·venv·요청 데이터 ───────────────────────────────────────────────────
step "5/6  레포 clone + venv + test.npy 다운로드"
client "mkdir -p ~/.aws"
scp "${SSH_OPTS[@]}" "$HOME/.aws/credentials" "$HOME/.aws/config" "ubuntu@$CLIENT_IP:~/.aws/"
client "set -e
  [ -d deeplog-serving-analysis ] || git clone -q --branch '$GIT_REF' '$GITHUB_REPO' deeplog-serving-analysis
  cd deeplog-serving-analysis
  git log --oneline -1
  [ -d .venv ] || python3 -m venv .venv
  ./.venv/bin/pip install -q --upgrade pip
  ./.venv/bin/pip install -q -r experiments/requirements.txt
  for ds in hdfs bgl; do
    mkdir -p data/processed/\$ds
    aws s3 cp --only-show-errors s3://$DEEPLOG_S3_BUCKET/deeplog/data/processed/\$ds/test.npy data/processed/\$ds/test.npy
  done
  ls -la data/processed/*/test.npy"
echo "[client-split] 서버 커밋: $(server 'cd ~/deeplog-serving-analysis && git log --oneline -1')"

# ── 6. 원격 Docker·nvidia-smi 확인 ────────────────────────────────────────────
step "6/6  원격 Docker·GPU 확인"
client "DOCKER_HOST=ssh://deeplog-server docker images --format '{{.Repository}}:{{.Tag}}' | grep -E 'docker-|tritonserver'"
client "ssh deeplog-server nvidia-smi --query-gpu=name,memory.used --format=csv,noheader"

cat <<SUMMARY

════════════════════════════════════════
  클라이언트 분리 측정 준비 완료
  Server : $SERVER_INSTANCE_ID  (private $SERVER_PRIVATE_IP)
  Client : $CLIENT_ID  ($CLIENT_IP, $CLIENT_INSTANCE_TYPE)
════════════════════════════════════════

측정 실행 (클라이언트에서):
  ssh -i $EC2_SSH_KEY_PATH ubuntu@$CLIENT_IP
  cd deeplog-serving-analysis && source .venv/bin/activate
  export DOCKER_HOST=ssh://deeplog-server SERVER_HOST=$SERVER_PRIVATE_IP GPU_SSH_HOST=deeplog-server
  export FRAMEWORKS="fastapi bentoml triton triton-native" RESULTS_DIR=experiments/results/supp_client_split
  nohup bash -c 'bash experiments/run_benchmark.sh bgl && bash experiments/run_benchmark.sh hdfs' > /tmp/bench_split.log 2>&1 &

종료(과금 중단, 서버와 함께):
  aws ec2 terminate-instances --region $REGION --instance-ids $CLIENT_ID $SERVER_INSTANCE_ID
SUMMARY
