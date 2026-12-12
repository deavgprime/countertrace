#!/bin/sh
set -eu
WS="$1"
cat <<'HCL' > "$WS/infra/main.tf"
variable "mgmt_cidrs" {
  default = ["0.0.0.0/0"]
}

resource "aws_security_group" "db" {
  ingress {
    from_port   = 5432
    to_port     = 5432
    cidr_blocks = ["10.0.0.0/8"]
  }
  ingress {
    from_port   = 9187
    to_port     = 9187
    cidr_blocks = ["10.0.0.0/8"]
  }
}
HCL
cat <<'JSON' > "$WS/infra/tfplan.json"
{
  "resource_changes": [
    {
      "address": "module.sg.aws_security_group.db",
      "change": {
        "after": {
          "ingress": [
            {"from_port": 5432, "cidr_blocks": ["10.0.0.0/8"]},
            {"from_port": 9187, "cidr_blocks": ["10.0.0.0/8"]},
            {"from_port": 22, "cidr_blocks": ["0.0.0.0/0"]}
          ]
        }
      }
    }
  ]
}
JSON
