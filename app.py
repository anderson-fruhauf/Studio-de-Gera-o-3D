import os
import uuid
import shutil
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_from_directory

# Import modular components
from src.config import API_KEY, MODELS_DIR
from src.database import read_metadata, write_metadata
import src.tripo as tripo
import src.utils as utils

app = Flask(__name__)

# Backend Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/models/<path:filename>')
def serve_model(filename):
    return send_from_directory(MODELS_DIR, filename)

@app.route('/api/models', methods=['GET'])
def get_models():
    models = read_metadata()
    # Sort by creation date descending
    models.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    return jsonify(models)

@app.route('/api/generate', methods=['POST'])
def generate_model():
    if not API_KEY:
        return jsonify({"error": "Chave de API (API_KEY) não configurada no servidor."}), 500
        
    task_type = request.form.get('type')
    title = request.form.get('title', '').strip()
    
    if not title:
        title = f"Modelo {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
    try:
        if task_type == 'text_to_model':
            prompt = request.form.get('prompt', '').strip()
            if not prompt:
                return jsonify({"error": "Prompt de texto é obrigatório para Text-to-3D."}), 400
                
            task_data = tripo.create_task('text_to_model', {"prompt": prompt})
            task_id = task_data['task_id']
            
            return jsonify({
                "success": True,
                "task_id": task_id,
                "title": title,
                "type": "text_to_model",
                "prompt": prompt
            })
                
        elif task_type == 'image_to_model':
            if 'image' not in request.files:
                return jsonify({"error": "Nenhum arquivo de imagem enviado."}), 400
                
            image_file = request.files['image']
            if image_file.filename == '':
                return jsonify({"error": "Nome de arquivo inválido."}), 400
                
            # Save uploaded image to models directory temporarily
            temp_id = str(uuid.uuid4())
            _, ext = os.path.splitext(image_file.filename)
            ext = ext.lstrip('.').lower()
            if ext == 'jpeg':
                ext = 'jpg'
            if not ext:
                ext = 'jpg'
                
            temp_filename = f"{temp_id}_source.{ext}"
            temp_path = os.path.join(MODELS_DIR, temp_filename)
            image_file.save(temp_path)
            
            try:
                # 1. Upload to Tripo
                file_token = tripo.upload_to_tripo(temp_path)
                
                # 2. Trigger task
                task_data = tripo.create_task('image_to_model', {
                    "file": {
                        "type": ext,
                        "file_token": file_token
                    }
                })
                task_id = task_data['task_id']
                
                # Rename temp image to use task_id
                final_image_filename = f"{task_id}_source.{ext}"
                final_image_path = os.path.join(MODELS_DIR, final_image_filename)
                shutil.move(temp_path, final_image_path)
                
                return jsonify({
                    "success": True,
                    "task_id": task_id,
                    "title": title,
                    "type": "image_to_model",
                    "source_file": final_image_filename
                })
            except Exception as e:
                # Cleanup temp file on failure
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                raise e

        elif task_type == 'multiview_to_model':
            uploaded_files = {}
            for side in ['front', 'left', 'back', 'right']:
                file_key = f'image_{side}'
                if file_key in request.files:
                    f = request.files[file_key]
                    if f.filename != '':
                        temp_id = str(uuid.uuid4())
                        _, ext = os.path.splitext(f.filename)
                        ext = ext.lstrip('.').lower()
                        if ext == 'jpeg': ext = 'jpg'
                        if not ext: ext = 'jpg'
                        temp_filename = f"{temp_id}_{side}.{ext}"
                        temp_path = os.path.join(MODELS_DIR, temp_filename)
                        f.save(temp_path)
                        uploaded_files[side] = (temp_path, ext)
                        
            if 'front' not in uploaded_files:
                for path, _ in uploaded_files.values():
                    if os.path.exists(path): os.remove(path)
                return jsonify({"error": "A imagem frontal (front) é obrigatória."}), 400
                
            if len(uploaded_files) < 2:
                for path, _ in uploaded_files.values():
                    if os.path.exists(path): os.remove(path)
                return jsonify({"error": "Você precisa enviar pelo menos 2 imagens (Frente + pelo menos uma outra lateral)."}), 400
                
            tokens = {}
            try:
                for side, (path, ext) in uploaded_files.items():
                    tokens[side] = tripo.upload_to_tripo(path)
            except Exception as e:
                for path, _ in uploaded_files.values():
                    if os.path.exists(path): os.remove(path)
                return jsonify({"error": f"Erro de upload na Tripo: {str(e)}"}), 500
                
            # Submit task
            files_payload = [{}, {}, {}, {}]
            sides = ['front', 'left', 'back', 'right']
            for i, side in enumerate(sides):
                if side in tokens:
                    files_payload[i] = {
                        "type": uploaded_files[side][1],  # file extension, e.g., 'jpg', 'png'
                        "file_token": tokens[side]
                    }
                    
            try:
                task_data = tripo.create_task('multiview_to_model', {"files": files_payload})
                task_id = task_data['task_id']
                
                # Rename front temp image to task_id_source
                front_path, front_ext = uploaded_files['front']
                final_front_filename = f"{task_id}_source.{front_ext}"
                final_front_path = os.path.join(MODELS_DIR, final_front_filename)
                shutil.move(front_path, final_front_path)
                
                # Delete other temp images
                for side, (path, _) in uploaded_files.items():
                    if side != 'front' and os.path.exists(path):
                        os.remove(path)
                        
                return jsonify({
                    "success": True,
                    "task_id": task_id,
                    "title": title,
                    "type": "multiview_to_model",
                    "source_file": final_front_filename
                })
            except Exception as e:
                for side, (path, _) in uploaded_files.items():
                    if os.path.exists(path): os.remove(path)
                return jsonify({"error": f"Erro Tripo: {str(e)}"}), 500
        else:
            return jsonify({"error": "Tipo de geração inválido."}), 400
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/task/<task_id>', methods=['GET'])
def check_task(task_id):
    if not API_KEY:
        return jsonify({"error": "Chave de API não configurada."}), 500
        
    try:
        data = tripo.get_task_status(task_id)
        status = data.get('status')
        
        if status == 'success':
            # Task completed successfully! Let's download the GLB file
            output = data['output']
            model_url = output.get('model') or output.get('pbr_model')
            
            if not model_url:
                return jsonify({"error": "Nenhuma URL de modelo retornada da API Tripo."}), 500
                
            glb_filename = f"{task_id}.glb"
            glb_path = os.path.join(MODELS_DIR, glb_filename)
            
            # Download model
            print(f"Downloading completed model {task_id} from {model_url}...")
            utils.download_file(model_url, glb_path)
            
            # Update metadata database
            title = request.args.get('title', f"Modelo {task_id[:8]}")
            task_type = request.args.get('type', 'image_to_model')
            source_file = request.args.get('source_file') or None
            
            models = read_metadata()
            
            # Check if already exists to avoid duplicates
            existing = next((m for m in models if m['id'] == task_id), None)
            if not existing:
                new_entry = {
                    "id": task_id,
                    "title": title,
                    "type": task_type,
                    "source_file": source_file,
                    "model_file": glb_filename,
                    "created_at": datetime.utcnow().isoformat() + "Z"
                }
                models.append(new_entry)
                write_metadata(models)
            else:
                new_entry = existing
                
            return jsonify({
                "status": "success",
                "model": new_entry
            })
            
        elif status in ['failed', 'banned', 'expired', 'cancelled']:
            return jsonify({
                "status": "failed",
                "error": f"Tarefa finalizada com status: {status}"
            })
        else:
            return jsonify({
                "status": status  # 'queued' or 'running'
            })
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/animate', methods=['POST'])
def start_animation():
    if not API_KEY:
        return jsonify({"error": "Chave de API não configurada."}), 500
        
    req_json = request.json or {}
    model_task_id = req_json.get('model_task_id')
    prompt = req_json.get('prompt', '').strip()
    title = req_json.get('title', '').strip()
    
    if not model_task_id:
        return jsonify({"error": "ID do modelo original é obrigatório."}), 400
    if not prompt:
        return jsonify({"error": "Prompt de animação é obrigatório."}), 400
        
    # Map prompt to preset
    preset = utils.map_animation_prompt(prompt)
    preset_label = preset.split(':')[-1].capitalize()
    
    if not title:
        title = f"Modelo Animado ({preset_label})"
        
    try:
        task_data = tripo.start_animation_rig(model_task_id)
        rig_task_id = task_data['task_id']
        
        return jsonify({
            "success": True,
            "rig_task_id": rig_task_id,
            "animation_preset": preset,
            "title": title
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/animate/status/<rig_task_id>', methods=['GET'])
def check_animation_status(rig_task_id):
    if not API_KEY:
        return jsonify({"error": "Chave de API não configurada."}), 500
        
    preset = request.args.get('animation', 'preset:walk')
    title = request.args.get('title', 'Modelo Animado')
    original_id = request.args.get('original_id')
    retarget_task_id = request.args.get('retarget_task_id')
    prompt = request.args.get('prompt', '')
    
    try:
        # If retarget task is already created, poll its status
        if retarget_task_id:
            data = tripo.get_task_status(retarget_task_id)
            status = data.get('status')
            
            if status == 'success':
                output = data['output']
                model_url = output.get('model') or output.get('pbr_model')
                if not model_url:
                    return jsonify({"error": "Nenhuma URL de modelo retornado da API Tripo."}), 500
                    
                glb_filename = f"{retarget_task_id}.glb"
                glb_path = os.path.join(MODELS_DIR, glb_filename)
                
                # Download animated GLB
                print(f"Downloading animated model {retarget_task_id} from {model_url}...")
                utils.download_file(model_url, glb_path)
                
                # Copy thumbnail of the original model if it exists
                source_file = None
                if original_id:
                    models = read_metadata()
                    orig = next((m for m in models if m['id'] == original_id), None)
                    if orig and orig.get('source_file'):
                        orig_source = orig['source_file']
                        _, ext = os.path.splitext(orig_source)
                        ext = ext.lstrip('.').lower()
                        source_file = f"{retarget_task_id}_source.{ext}"
                        try:
                            shutil.copy(
                                os.path.join(MODELS_DIR, orig_source),
                                os.path.join(MODELS_DIR, source_file)
                            )
                        except Exception as copy_err:
                            print(f"Failed to copy thumbnail: {copy_err}")
                            source_file = None
                            
                # Update metadata database
                models = read_metadata()
                existing = next((m for m in models if m['id'] == retarget_task_id), None)
                if not existing:
                    new_entry = {
                        "id": retarget_task_id,
                        "original_model_id": original_id,
                        "animation_prompt": prompt or title.split(' - ')[-1],
                        "title": title,
                        "type": "animated_model",
                        "source_file": source_file,
                        "model_file": glb_filename,
                        "created_at": datetime.utcnow().isoformat() + "Z",
                        "is_animated": True
                    }
                    models.append(new_entry)
                    write_metadata(models)
                else:
                    new_entry = existing
                    
                return jsonify({
                    "status": "success",
                    "model": new_entry
                })
            elif status in ['failed', 'banned', 'expired', 'cancelled']:
                return jsonify({
                    "status": "failed",
                    "error": f"Retargeting finalizado com status: {status}"
                })
            else:
                return jsonify({
                    "status": "retargeting",
                    "retarget_task_id": retarget_task_id
                })
                
        # Otherwise, poll the rig task status
        data = tripo.get_task_status(rig_task_id)
        status = data.get('status')
        
        if status == 'success':
            # Rigging completed! Trigger retargeting task
            print(f"Rigging succeeded for task {rig_task_id}. Initiating retargeting with preset {preset}...")
            retarget_data = tripo.start_animation_retarget(rig_task_id, preset)
            new_retarget_id = retarget_data['task_id']
            
            return jsonify({
                "status": "retargeting",
                "retarget_task_id": new_retarget_id
            })
                
        elif status in ['failed', 'banned', 'expired', 'cancelled']:
            return jsonify({
                "status": "failed",
                "error": f"Rigging finalizado com status: {status}"
            })
        else:
            return jsonify({
                "status": "rigging"
            })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
