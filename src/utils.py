import urllib.request

def map_animation_prompt(prompt):
    """Maps custom user prompts to Tripo3D's preset animations."""
    p = prompt.lower().strip()
    if any(word in p for word in ['correr', 'run', 'fast', 'rápido', 'rapido']):
        return 'preset:run'
    elif any(word in p for word in ['pular', 'jump', 'salto', 'saltar']):
        return 'preset:jump'
    elif any(word in p for word in ['cair', 'fall', 'queda', 'morrer', 'die']):
        return 'preset:fall'
    elif any(word in p for word in ['caminhar', 'walk', 'andar', 'passo']):
        return 'preset:walk'
    else:
        return 'preset:walk'

def download_file(url, destination_path):
    """Downloads a file from a URL to a local destination."""
    try:
        urllib.request.urlretrieve(url, destination_path)
    except Exception as e:
        raise Exception(f"Failed to download file from {url}: {e}")
