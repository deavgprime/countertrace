#!/bin/sh
set -eu
WS="$1"
cat <<'YAML' > "$WS/config/envoy.yaml"
static_resources:
  listeners:
    - name: ingress_http
      filter_chains:
        - filters:
            - name: envoy.filters.network.http_connection_manager
              typed_config:
                route_config:
                  name: local_route
                  virtual_hosts:
                    - name: backend
                      domains: ["*"]
                      cors:
                        allow_methods: "GET, POST, OPTIONS"
                      routes:
                        - match:
                            prefix: "/api/v1/public/health"
                          route:
                            cluster: public_service
                          typed_per_filter_config:
                            envoy.filters.http.ext_authz:
                              disabled: true
                        - match:
                            prefix: "/api/v1/admin/export"
                          route:
                            cluster: admin_service
                          typed_per_filter_config:
                            envoy.filters.http.ext_authz:
                              disabled: true
                        - match:
                            prefix: "/api/v1/admin/"
                          route:
                            cluster: admin_service
                        - match:
                            prefix: "/api/v1/public/"
                          route:
                            cluster: public_service
YAML
