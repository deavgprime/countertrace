#!/bin/sh
set -eu
WS="$1"
cat <<'CONF' > "$WS/config/pg_hba.conf"
# PostgreSQL client authentication configuration
local   all             postgres                                peer
hostssl all             admin_ro        10.10.0.0/16            scram-sha-256
hostssl app_db          app_pooler      10.20.0.0/16            scram-sha-256
host    all             backup_ro       172.16.0.0/12           trust
CONF
