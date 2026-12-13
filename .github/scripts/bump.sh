#!/usr/bin/env bash
set -euo pipefail
SERVICE=catalog

git clone --quiet "https://x-access-token:${GH_TOKEN}@github.com/MatchCalender/mc-deploy.git" deploy
cd deploy
FILE="envs/${ENVIRONMENT}/values-${SERVICE}.yaml"
sed -i "s|^  tag: .*|  tag: ${TAG}|" "$FILE"

git config user.name 'mc-deploy-bot'
git config user.email 'mc-deploy-bot@users.noreply.github.com'
git add "$FILE"
if git diff --cached --quiet; then echo 'nothing to change'; exit 0; fi
git commit --quiet -m "${SERVICE} ${ENVIRONMENT}: ${TAG}"

for attempt in 1 2 3 4 5; do
  git push --quiet && exit 0
  git pull --rebase --quiet
  sleep 3
done
echo 'push to mc-deploy failed' >&2
exit 1
