#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script pentru validarea calității transcrierii - Persoana 2
Selectează aleatoriu segmente pentru verificare manuală
"""
import json
import random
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

# Configurare cu căi absolute
MANIFESTS = [
    os.path.join(PROJECT_ROOT, "src", "data", "manifests", "train_manifest.jsonl"),
    os.path.join(PROJECT_ROOT, "src", "data", "manifests", "val_manifest.jsonl"),
    os.path.join(PROJECT_ROOT, "src", "data", "manifests", "test_manifest.jsonl")
]

SAMPLE_SIZE = 15  # Câte segmente să verifici manual


def load_all_segments(manifests):
    """Încarcă toate segmentele din manifeste"""
    all_segments = []
    for manifest_path in manifests:
        if not os.path.exists(manifest_path):
            print(f"⚠️  {manifest_path} nu există!")
            continue

        with open(manifest_path, 'r', encoding='utf-8') as f:
            for line in f:
                data = json.loads(line)
                all_segments.append(data)

    return all_segments


def select_random_sample(segments, sample_size):
    """Selectează aleatoriu segmente pentru verificare"""
    if len(segments) < sample_size:
        sample_size = len(segments)

    return random.sample(segments, sample_size)


def print_verification_template(segments):
    """Afișează template pentru verificare manuală"""
    print("\n" + "="*80)
    print("📋 VERIFICARE MANUALĂ TRANSCRIERI")
    print("="*80)
    print(f"\n👉 Ascultă fiecare fișier audio și verifică dacă textul corespunde.")
    print(f"👉 Notează erorile pe categorii:\n")
    print("   1. DIACRITICE (ă/a, â/a, î/i, ș/s, ț/t)")
    print("   2. REGIONALISME/ARHAISME (cuvinte rare netranscrise corect)")
    print("   3. CIFRE (123 vs 'o sută douăzeci și trei')")
    print("   4. OMISIUNI (cuvinte lipsă)")
    print("   5. ADĂUGĂRI (cuvinte în plus)")
    print("   6. SUBSTITUIRI (cuvinte înlocuite greșit)\n")

    for i, segment in enumerate(segments, 1):
        print(f"\n{'─'*80}")
        print(f"SEGMENT {i}/{len(segments)}")
        print(f"{'─'*80}")
        print(f"📂 Fișier: {segment['audio_filepath']}")
        print(f"⏱️  Durată: {segment['duration']:.2f}s")
        print(f"\n📝 TRANSCRIERE:")
        print(f"   {segment['text']}")
        print(f"\n✍️  ERORI GĂSITE:")
        print(f"   [ ] Corect")
        print(f"   [ ] Diacritice greșite: _________________________")
        print(f"   [ ] Regionalisme: _______________________________")
        print(f"   [ ] Cifre greșite: ______________________________")
        print(f"   [ ] Alte erori: _________________________________")

        # Comandă pentru ascultare (Windows)
        print(f"\n🔊 Pentru a asculta (Windows):")
        print(f'   "{segment["audio_filepath"]}"')

    print(f"\n{'='*80}")
    print("📊 SUMAR VERIFICARE")
    print(f"{'='*80}")
    print(f"Total segmente verificate: {len(segments)}")
    print(f"Segmente corecte: _____ / {len(segments)}")
    print(f"Acuratețe estimată: _____ %")
    print(f"\nCategorii erori:")
    print(f"  - Diacritice: _____ segmente")
    print(f"  - Regionalisme: _____ segmente")
    print(f"  - Cifre: _____ segmente")
    print(f"  - Altele: _____ segmente")
    print(f"\n{'='*80}\n")


def save_sample_to_file(segments, output_file):
    """Salvează eșantionul într-un fișier pentru urmărire"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# VERIFICARE MANUALĂ TRANSCRIERI\n\n")

        for i, segment in enumerate(segments, 1):
            f.write(f"\n## SEGMENT {i}/{len(segments)}\n")
            f.write(f"- **Fișier**: `{segment['audio_filepath']}`\n")
            f.write(f"- **Durată**: {segment['duration']:.2f}s\n")
            f.write(f"- **Transcriere**: {segment['text']}\n")
            f.write(f"\n**Verificare**:\n")
            f.write(f"- [ ] Corect\n")
            f.write(f"- [ ] Erori: _______________\n\n")
            f.write(f"---\n")

        f.write(f"\n## SUMAR\n")
        f.write(f"- Total verificate: {len(segments)}\n")
        f.write(f"- Corecte: _____ / {len(segments)}\n")
        f.write(f"- Acuratețe: _____ %\n")


if __name__ == "__main__":
    print("🚀 Încărcare segmente...")
    all_segments = load_all_segments(MANIFESTS)
    print(f"   Total segmente găsite: {len(all_segments)}")

    print(f"\n🎲 Selectare {SAMPLE_SIZE} segmente aleatorii...")
    sample = select_random_sample(all_segments, SAMPLE_SIZE)

    # Afișează template pentru verificare
    print_verification_template(sample)

    # Salvează într-un fișier markdown pentru urmărire
    output_file = os.path.join(PROJECT_ROOT, "src", "data", "docs", "VERIFICARE_MANUALA.md")
    save_sample_to_file(sample, output_file)
    print(f"✅ Template salvat în: {output_file}")
    print(f"\n💡 Poți edita {output_file} pe măsură ce verifici segmentele!")
