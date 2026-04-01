import os
import json
from faster_whisper import WhisperModel

# 1. Configurare
# Folosim path-uri relative la rădăcina proiectului pentru consistență
audio_dir = "src/data/processed/v2" 
manifest_output_dir = "src/data/manifests/individual"
manifest_filename = "v2_manifest.jsonl" # Am pus extensia .jsonl pentru VS Code

# Ne asigurăm că folderul de destinație există
if not os.path.exists(manifest_output_dir):
    os.makedirs(manifest_output_dir)
    print(f"📁 Creat folderul: {manifest_output_dir}")

model = WhisperModel("large-v3", device="cuda", compute_type="float16")
manifest_entries = []

# 2. Procesare în buclă
if not os.path.exists(audio_dir):
    print(f"❌ Eroare: Folderul {audio_dir} nu a fost găsit!")
else:
    files = [f for f in os.listdir(audio_dir) if f.endswith(".wav")]
    files.sort()

    print(f"🚀 Procesare {len(files)} fișiere din {audio_dir} pe GPU...")

    for filename in files:
        path = os.path.join(audio_dir, filename)
        segments, info = model.transcribe(path, beam_size=5, language="ro")
        text = " ".join([s.text for s in segments]).strip()
        
        # Păstrăm calea audio_filepath relativă la rădăcina proiectului
        manifest_entries.append({
            "audio_filepath": f"src/data/processed/v2/{filename}",
            "duration": round(info.duration, 2),
            "text": text
        })
        print(f"✅ Procesat: {filename}")

    # 3. Salvare Manifest în folderul specificat
    output_path = os.path.join(manifest_output_dir, manifest_filename)
    with open(output_path, "w", encoding="utf-8") as f:
        for entry in manifest_entries:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    print(f"\n✨ Manifest salvat cu succes în: {output_path}")