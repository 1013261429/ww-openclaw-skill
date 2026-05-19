import json
import urllib.request
import os

APP_ID = "cli_a96717430579dbd4"
APP_SECRET = "6PZr8dQ1Ia79aN02NKMvRcXdIY5PZi6v"
USER_ID = "ou_adc05ce938c983d995beec2cf3df0244"
FILE_PATH = "/root/.openclaw/workspace/reports/TRE_2025_Interactive.html"

def get_tenant_token():
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    data = json.dumps({"app_id": APP_ID, "app_secret": APP_SECRET}).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())["tenant_access_token"]

def upload_file(token, file_path):
    url = "https://open.feishu.cn/open-apis/im/v1/files"
    boundary = "----PyForm"
    with open(file_path, 'rb') as f:
        fc = f.read()
    fn = os.path.basename(file_path)
    
    body = b""
    body += (f"------{boundary}\r\n" +
             f"Content-Disposition: form-data; name=\"file_type\"\r\n\r\n" +
             f"stream\r\n").encode()
    body += (f"------{boundary}\r\n" +
             f"Content-Disposition: form-data; name=\"file_name\"\r\n\r\n" +
             f"{fn}\r\n").encode()
    body += (f"------{boundary}\r\n" +
             f'Content-Disposition: form-data; name="file"; filename="{fn}"' +
             f"\r\nContent-Type: text/html\r\n\r\n").encode()
    body += fc
    body += f"\r\n------{boundary}--\r\n".encode()
    
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", f"multipart/form-data; boundary=----{boundary}")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())["data"]["file_key"]

def send_file_message(token, user_id, file_key):
    url = "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id"
    data = json.dumps({
        "receive_id": user_id,
        "msg_type": "file",
        "content": json.dumps({"file_key": file_key})
    }).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read().decode())
        return result.get("code") == 0

token = get_tenant_token()
file_key = upload_file(token, FILE_PATH)
success = send_file_message(token, USER_ID, file_key)
print("发送成功!" if success else "发送失败")
