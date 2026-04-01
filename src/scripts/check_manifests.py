import json
import os

# --- CONFIGURARE ---
# Lista cu manifestele pe care vrei să le verifici
MANIFESTE_DE_VERIFICAT = [
    "src/data/manifests/train_manifest.jsonl",
    "src/data/manifests/val_manifest.jsonl",
    "src/data/manifests/test_manifest.jsonl"
]

def verifica_existenta_fisierelor(manifest_path):
    if not os.path.exists(manifest_path):
        print(f"❌ Manifestul NU a fost găsit: {manifest_path}")
        return

    print(f"🔍 Verific manifestul: {manifest_path}")
    
    missing_count = 0
    total_count = 0
    
    with open(manifest_path, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            total_count += 1
            try:
                data = json.loads(line)
                filepath = data.get("audio_filepath")
                
                # Verificăm dacă fișierul există pe disc
                if not os.path.exists(filepath):
                    print(f"   ⚠️ [LIPSEȘTE] Linia {i}: {filepath}")
                    missing_count += 1
            except json.JSONDecodeError:
                print(f"   ❌ [EROARE FORMAT] Linia {i} nu este un JSON valid.")

    if missing_count == 0:
        print(f"   ✅ Succes! Toate cele {total_count} fișiere audio sunt la locul lor.\n")
    else:
        print(f"   ❌ Atenție: {missing_count} din {total_count} fișiere lipsesc!\n")

if __name__ == "__main__":
    # Verificăm locația curentă (CWD) pentru a fi siguri de unde rulăm
    print(f"📂 Folderul curent de lucru: {os.getcwd()}\n")
    
    for manifest in MANIFESTE_DE_VERIFICAT:
        verifica_existenta_fisierelor(manifest)