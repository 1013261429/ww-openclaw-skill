#!/usr/bin/env python3
"""
Send file via Feishu API
"""
import json
import urllib.request
import os

# Feishu app credentials
APP_ID = "cli_a96717430579dbd4"
APP_SECRET = "6PZr8dQ1Ia79aN02NKMvRcXdIY5PZi6v"

# User open_id
USER_ID = "ou_c8979b204f3e1ec4a37a8442458f79b9"

# File to send
FILE_PATH = "/root/.openclaw/workspace/物流研究示例论文.docx"

def get_tenant_token():
    """Get tenant access token"""
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    data = json.dumps({"app_id": APP_ID, "app_secret": APP_SECRET}).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read().decode())
            if result.get("code") == 0:
                return result["tenant_access_token"]
            else:
                print(f"Error getting token: {result}")
                return None
    except Exception as e:
        print(f"Exception: {e}")
        return None

def upload_file(token, file_path):
    """Upload file to Feishu"""
    url = "https://open.feishu.cn/open-apis/im/v1/files"
    
    boundary = "----PythonFormBoundary"
    
    # Build multipart form data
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
    
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read().decode())
            if result.get("code") == 0:
                return result["data"]["file_key"]
            else:
                print(f"Upload error: {result}")
                return None
    except Exception as e:
        print(f"Upload exception: {e}")
        return None

def send_file_message(token, user_id, file_key):
    """Send file message to user"""
    url = "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id"
    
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
            if result.get("code") == 0:
                print("✅ File sent successfully!")
                return True
            else:
                print(f"Send error: {result}")
                return False
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code} - {e.reason}")
        print(f"Response: {e.read().decode()}")
        return False
    except Exception as e:
        print(f"Send exception: {e}")
        return False

def main():
    print("🚀 Starting file send...")
    
    # Check file exists
    if not os.path.exists(FILE_PATH):
        print(f"❌ File not found: {FILE_PATH}")
        return
    
    # Get token
    print("1️⃣ Getting access token...")
    token = get_tenant_token()
    if not token:
        print("❌ Failed to get token")
        return
    print("✅ Token obtained")
    
    # Upload file
    print(f"2️⃣ Uploading file: {os.path.basename(FILE_PATH)}...")
    file_key = upload_file(token, FILE_PATH)
    if not file_key:
        print("❌ Failed to upload file")
        return
    print(f"✅ File uploaded, key: {file_key}")
    
    # Send message
    print("3️⃣ Sending file message...")
    if send_file_message(token, USER_ID, file_key):
        print("🎉 All done! File sent to Feishu chat.")
    else:
        print("❌ Failed to send message")

if __name__ == "__main__":
    main()
