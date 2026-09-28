#!/bin/bash
# gql.sh '<query>'  -> raw JSON from Linear
curl -sS https://api.linear.app/graphql \
  -H "Authorization: $LINEAR_API_KEY" \
  -H "Content-Type: application/json" \
  --data @<(python3 -c 'import json,sys; print(json.dumps({"query":sys.argv[1]}))' "$1")
