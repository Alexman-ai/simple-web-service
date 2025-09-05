#!/usr/bin/env bash
# Render에서 앱 시작용
export PORT=${PORT:=10000}  # Render에서 자동으로 PORT 환경 변수 제공
gunicorn app:app -b 0.0.0.0:$PORT
