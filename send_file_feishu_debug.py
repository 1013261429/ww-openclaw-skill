#!/usr/bin/env python3
"""
Send file via Feishu API - Debug version
"""
import json
import urllib.request
import os

APP_ID = "cli_a96717430579dbd4"
APP_SECRET = "6PZr8dQ1Ia79aN02NKMvRcXdIY5PZi6v"
USER_ID = "ou_c8979b204f3e1ec4a37a8442458f79b9"
FILE_PATH = "/root/.openclaw/workspace/物流研究示例论文.docx"

def get_tenant_token():
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    data = json.dumps({"app_id": APP_ID, "app_secret": APP_SECRET}).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read().decode())
        print(f"Token response: {result}")
        if result.get("code") == 0:
            return result["tenant_access_token"]
        else:
            return None

def upload_file(token, file_path):
    url = "https://open.feishu.cn/open-apis/im/v1/files"
    boundary = "----PythonFormBoundary"
    
    with open(file_path, 'rb') as f:
        file_content = f.read()
    
    filename = os.path.basename(file_path)
    
    body = (
        f"------{boundary}\r\n"
        f'Content-Disposition: form-data; name="file_type"\r\n\r\n'
        f"stream\r\n"
        f"------{boundary}\r\n"
        f'Content-Disposition: form-data; name="file_name"\r\n\r\n'
        f"{filename}\r\n"
        f"------{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document\r\n\r\n"
    ).encode() + file_content + f"\r\n------{boundary}--\r\n".encode()
    
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", f"multipart/form-data; boundary=----{boundary}")
    
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read().decode())
        print(f"Upload response: {result}")
        if result.get("code") == 0:
            return result["data"]["file_key"]
        else:
            return None

def send_file_message(token, user_id, file_key):
    # 尝试不同的API endpoint
    urls = [
        f"https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id",
        f"https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=union_id",
        f"https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=user_id",
    ]
    
    for url in urls:
        print(f"\nTrying URL: {url}")
        data = json.dumps({
            "receive_id": user_id,
            "msg_type": "file",
            "content": json.dumps({"file_key": file_key})
        }).encode()
        
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Authorization", f"Bearer {token}")
        req.add_header("Content-Type", "application/json")
        
        try:
            with urllib.request.urlopen(req) as resp:
                result = json.loads(resp.read().decode())
                print(f"Success! Response: {result}")
                return True
        except urllib.error.HTTPError as e:
            error_body = e.read().decode()
            print(f"HTTP Error {e.code}: {error_body}")
            try:
                error_json = json.loads(error_body)
                print(f"Error detail: {error_json}")
            except:
                pass
    return False

def main():
    print("🚀 Starting file send (debug mode)...\n")
    
    if not os.path.exists(FILE_PATH):
        print(f"❌ File not found: {FILE_PATH}")
        return
    
    print("1️⃣ Getting access token...")
    token = get_tenant_token()
    if not token:
        print("❌ Failed to get token")
        return
    print("✅ Token obtained\n")
    
    print(f"2️⃣ Uploading file: {os.path.basename(FILE_PATH)}...")
    file_key = upload_file(token, FILE_PATH)
    if not file_key:
        print("❌ Failed to upload file")
        return
    print(f"✅ File uploaded, key: {file_key}\n")
    
    print("3️⃣ Sending file message (trying multiple methods)...")
    if send_file_message(token, USER_ID, file_key):
        print("\n🎉 All done! File sent.")
    else:
        print("\n❌ All methods failed. Let's try uploading to drive instead...")
        
        # Try uploading to personal drive and sharing
        print("\n4️⃣ Trying to upload to drive...")
        # This requires drive API which may have different permissions
        print("Drive upload not implemented in this script.")

if __name__ == "__main__":
    main()
