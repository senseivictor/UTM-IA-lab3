#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json
import os
import sys

# Fix encoding pentru Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Găsește rădăcina proiectului
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))  # Urcă 2 niveluri

# --- CONFIGURARE ---
# Lista cu manifestele pe care vrei să le verifici (căi absolute)
MANIFESTE_DE_VERIFICAT = [
    os.path.join(PROJECT_ROOT, "src", "data", "manifests", "train_manifest.jsonl"),
    os.path.join(PROJECT_ROOT, "src", "data", "manifests", "val_manifest.jsonl"),
    os.path.join(PROJECT_ROOT, "src", "data", "manifests", "test_manifest.jsonl")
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

                # Construiește calea absolută (manifestele au căi relative)
                if not os.path.isabs(filepath):
                    filepath_abs = os.path.join(PROJECT_ROOT, filepath)
                else:
                    filepath_abs = filepath

                # Verificăm dacă fișierul există pe disc
                if not os.path.exists(filepath_abs):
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