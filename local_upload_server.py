import os
from flask import Flask, request, jsonify, make_response

# --- 설정 ---
# 서버가 리스닝할 포트
PORT = 8080
# 업로드된 파일이 저장될 디렉토리
UPLOAD_DIR = "uploads"
# 리스닝할 호스트. 0.0.0.0은 모든 네트워크 인터페이스에서 접속 가능하게 합니다.
HOST = "0.0.0.0"
# ---------------------

app = Flask(__name__)

# 업로드 디렉토리가 없으면 생성합니다.
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.route('/v1.4/<dongle_id>/upload_url/', methods=['GET'])
def get_upload_url(dongle_id):
    """
    openpilot의 uploader가 호출하는 API를 흉내 내는 엔드포인트입니다.
    업로드할 파일의 경로(path)를 파라미터로 받아,
    실제로 파일을 PUT할 로컬 서버의 URL을 반환합니다.
    """
    file_path = request.args.get('path')
    if not file_path:
        return jsonify({"error": "Missing 'path' parameter"}), 400

    print(f"[{dongle_id}] >> URL 요청: {file_path}")

    # openpilot 기기가 파일을 PUT 요청으로 보낼 URL을 생성합니다.
    # file_path에 '/'가 포함될 수 있으므로 경로로 처리합니다.
    local_put_url = f"http://{request.host}/upload_file/{file_path}"

    response_data = {
        "url": local_put_url,
        "headers": {}
    }

    return jsonify(response_data)

@app.route('/upload_file/<path:file_path>', methods=['PUT'])
def upload_file(file_path):
    """
    PUT 요청으로 전송된 파일 데이터를 받아 저장하는 엔드포인트입니다.
    """
    # 보안을 위해 파일 경로에서 상위 디렉토리 이동(..)을 막고,
    # 로컬 파일 시스템에 저장하기 위해 경로 구분자를 '_'로 변경합니다.
    local_filename = os.path.join(UPLOAD_DIR, file_path.replace('/', '_').replace('\\\\', '_'))

    try:
        # 파일 경로에 디렉토리가 포함된 경우, 해당 디렉토리를 생성합니다.
        os.makedirs(os.path.dirname(local_filename), exist_ok=True)

        # 요청의 본문(body)에 있는 데이터를 파일에 씁니다.
        with open(local_filename, 'wb') as f:
            f.write(request.data)

        print(f"파일 저장 성공: {local_filename} ({len(request.data) / 1024:.2f} KB)")
        # 성공 시 201 Created 응답을 보냅니다.
        return make_response("", 201)

    except Exception as e:
        print(f"파일 저장 실패: {local_filename}, 오류: {e}")
        return jsonify({"error": "Failed to save file"}), 500

if __name__ == '__main__':
    print(f"### Openpilot 로컬 업로드 서버 시작 ###")
    print(f"서버 주소: http://{HOST}:{PORT}")
    print(f"업로드된 파일은 '{UPLOAD_DIR}' 폴더에 저장됩니다.")
    print("-----------------------------------------")
    app.run(host=HOST, port=PORT)