import os
import json
import librosa
# import torch
from faster_whisper import WhisperModel

# --- CONFIGURARE ---
ROOT_PROCESSED = "src/data/processed"

def genereaza_manifeste_faster_cuda(root_dir):
    # Verificăm dacă CUDA este disponibil pentru MX350
    # device = "cuda" if torch.cuda.is_available() else "cpu"
    # Pe GPU folosim float16 pentru viteză, pe CPU forțăm int8 sau float32
    # compute_type = "float16" if device == "cuda" else "int8"
    
    # print(f"🚀 Inițiasssslizez Faster-Whisper pe: {device.upper()} (Model: tiny)")
    
    # Inițializăm modelul
    # MX350 are 2GB VRAM, deci 'tiny' sau 'base' sunt ideale
    model = WhisperModel(
        "tiny", 
        device="cuda", 
        compute_type="float16",
        device_index=1 # Folosește prima placă NVIDIA detectată
    )
    
    subfoldere = [f for f in os.listdir(root_dir) if os.path.isdir(os.path.join(root_dir, f))]
    
    if not subfoldere:
        print(f"⚠️ Nu am gasit subfoldere in {root_dir}")
        return

    for folder in subfoldere:
        cale_folder = os.path.join(root_dir, folder)
        cale_manifest = os.path.join(root_dir, f"{folder}_manifest.jsonl")
        
        audio_files = [f for f in os.listdir(cale_folder) if f.endswith(".wav")]
        audio_files.sort()

        if not audio_files:
            continue

        # --- VERIFICARE PROGRES EXISTENT ---
        procesate = set()
        if os.path.exists(cale_manifest):
            with open(cale_manifest, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        data = json.loads(line)
                        filename = os.path.basename(data["audio_filepath"])
                        procesate.add(filename)
                    except:
                        continue
            print(f"🔄 Progres găsit pentru [{folder}]. Sar peste {len(procesate)} segmente.")

        print(f"\n🎙️ Procesez folderul [{folder}] ({len(audio_files)} segmente total)...")

        with open(cale_manifest, "a", encoding="utf-8") as f_out:
            for i, file_name in enumerate(audio_files):
                if file_name in procesate:
                    continue

                audio_path = os.path.join(cale_folder, file_name)
                
                try:
                    # 1. Obținem durata
                    duration = librosa.get_duration(path=audio_path)
                    
                    # 2. Transcriere cu Faster-Whisper
                    # beam_size=5 este un echilibru bun între viteză și acuratețe
                    segments, info = model.transcribe(audio_path, language="ro", beam_size=5)
                    
                    # Faster-Whisper returnează un generator de segmente
                    text_transcris = " ".join([s.text for s in segments]).strip().lower()
                    
                    # 3. Creăm intrarea
                    entry = {
                        "audio_filepath": os.path.abspath(audio_path),
                        "duration": round(duration, 2),
                        "text": text_transcris
                    }
                    
                    # 4. Salvare incrementală
                    f_out.write(json.dumps(entry, ensure_ascii=False) + "\n")
                    f_out.flush()
                    
                    print(f"   [{i+1}/{len(audio_files)}] {file_name} -> OK")
                    
                except Exception as e:
                    print(f"   ❌ Eroare la segmentul {file_name}: {e}")

        print(f"✅ Manifest actualizat: {cale_manifest}")

if __name__ == "__main__":
    genereaza_manifeste_faster_cuda(ROOT_PROCESSED)