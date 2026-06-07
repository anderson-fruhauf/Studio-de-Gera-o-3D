import os
import json
import uuid
import mimetypes
import urllib.request
import urllib.error
from src.config import API_KEY

def _send_request(url, method='POST', payload=None):
    """Internal helper to send authorized JSON requests to the Tripo3D API."""
    if not API_KEY:
        raise Exception("API_KEY is not defined in the environment configuration.")

    req_data = None
    headers = {
        'Authorization': f'Bearer {API_KEY}'
    }

    if payload is not None:
        req_data = json.dumps(payload).encode('utf-8')
        headers['Content-Type'] = 'application/json'

    req = urllib.request.Request(
        url,
        data=req_data,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(req) as res:
            res_data = json.loads(res.read().decode('utf-8'))
            if res_data.get('code') != 0:
                raise Exception(f"Tripo error: {res_data.get('message')}")
            return res_data.get('data')
    except urllib.error.HTTPError as e:
        error_content = e.read().decode('utf-8')
        raise Exception(f"HTTP Error {e.code}: {error_content}")

def upload_to_tripo(file_path):
    """Uploads a file to Tripo3D and returns its file/image token."""
    if not API_KEY:
        raise Exception("API_KEY is not defined in the environment configuration.")

    url = "https://api.tripo3d.ai/v2/openapi/upload"
    boundary = uuid.uuid4().hex
    
    with open(file_path, 'rb') as f:
        file_content = f.read()
        
    filename = os.path.basename(file_path)
    mime_type, _ = mimetypes.guess_type(file_path)
    if not mime_type:
        mime_type = 'application/octet-stream'
        
    body = []
    body.append(f'--{boundary}'.encode('utf-8'))
    body.append(f'Content-Disposition: form-data; name="file"; filename="{filename}"'.encode('utf-8'))
    body.append(f'Content-Type: {mime_type}'.encode('utf-8'))
    body.append(b'')
    body.append(file_content)
    body.append(f'--{boundary}--'.encode('utf-8'))
    body.append(b'')
    
    body_bytes = b'\r\n'.join(body)
    
    req = urllib.request.Request(
        url,
        data=body_bytes,
        headers={
            'Authorization': f'Bearer {API_KEY}',
            'Content-Type': f'multipart/form-data; boundary={boundary}',
            'Content-Length': str(len(body_bytes))
        },
        method='POST'
    )
    
    try:
        with urllib.request.urlopen(req) as res:
            res_data = json.loads(res.read().decode('utf-8'))
            if res_data.get('code') != 0:
                raise Exception(f"Upload failed: {res_data.get('message')}")
            token = res_data['data'].get('file_token') or res_data['data'].get('image_token')
            if not token:
                raise Exception("Token not found in upload response.")
            return token
    except urllib.error.HTTPError as e:
        error_content = e.read().decode('utf-8')
        raise Exception(f"HTTP Error {e.code}: {error_content}")

def create_task(task_type, payload):
    """Creates a task on Tripo3D (e.g., text_to_model, image_to_model, multiview_to_model)."""
    url = "https://api.tripo3d.ai/v2/openapi/task"
    full_payload = {"type": task_type}
    full_payload.update(payload)
    return _send_request(url, method='POST', payload=full_payload)

def get_task_status(task_id):
    """Retrieves the status of a specific task."""
    url = f"https://api.tripo3d.ai/v2/openapi/task/{task_id}"
    return _send_request(url, method='GET')

def start_animation_rig(model_task_id):
    """Submits an animate_rig task to rig a model."""
    url = "https://api.tripo3d.ai/v2/openapi/task"
    payload = {
        "type": "animate_rig",
        "original_model_task_id": model_task_id,
        "out_format": "glb"
    }
    return _send_request(url, method='POST', payload=payload)

def start_animation_retarget(rig_task_id, preset):
    """Submits an animate_retarget task to animate a rigged model with a preset."""
    url = "https://api.tripo3d.ai/v2/openapi/task"
    payload = {
        "type": "animate_retarget",
        "original_model_task_id": rig_task_id,
        "animation": preset,
        "out_format": "glb"
    }
    return _send_request(url, method='POST', payload=payload)
