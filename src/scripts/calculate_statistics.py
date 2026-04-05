#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script pentru calcularea statisticilor finale ale dataset-ului - Persoana 2
"""
import json
import os
import sys
from collections import defaultdict

# Fix encoding pentru Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Găsește rădăcina proiectului
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))  # Urcă 2 niveluri

# Configurare cu căi absolute
MANIFESTS = {
    'train': os.path.join(PROJECT_ROOT, "src", "data", "manifests", "train_manifest.jsonl"),
    'val': os.path.join(PROJECT_ROOT, "src", "data", "manifests", "val_manifest.jsonl"),
    'test': os.path.join(PROJECT_ROOT, "src", "data", "manifests", "test_manifest.jsonl")
}


def load_manifest(manifest_path):
    """Încarcă un manifest JSONL"""
    segments = []
    if not os.path.exists(manifest_path):
        print(f"⚠️  {manifest_path} nu există!")
        return segments

    with open(manifest_path, 'r', encoding='utf-8') as f:
        for line in f:
            segments.append(json.loads(line))

    return segments


def calculate_statistics(manifests_dict):
    """Calculează statistici complete pentru dataset"""

    stats = {
        'total': {
            'segments': 0,
            'duration_seconds': 0,
            'duration_hours': 0,
            'total_words': 0,
            'total_chars': 0,
            'min_duration': float('inf'),
            'max_duration': 0,
            'durations': []
        },
        'by_split': {},
        'by_source': defaultdict(lambda: {
            'segments': 0,
            'duration': 0,
            'words': 0
        })
    }

    all_segments = []

    # Procesare pe split-uri (train/val/test)
    for split_name, manifest_path in manifests_dict.items():
        segments = load_manifest(manifest_path)
        all_segments.extend(segments)

        split_stats = {
            'segments': len(segments),
            'duration_seconds': sum(s['duration'] for s in segments),
            'total_words': sum(len(s['text'].split()) for s in segments),
            'total_chars': sum(len(s['text']) for s in segments)
        }
        split_stats['duration_hours'] = split_stats['duration_seconds'] / 3600
        split_stats['avg_duration'] = (
            split_stats['duration_seconds'] / split_stats['segments']
            if split_stats['segments'] > 0 else 0
        )
        split_stats['avg_words_per_segment'] = (
            split_stats['total_words'] / split_stats['segments']
            if split_stats['segments'] > 0 else 0
        )

        stats['by_split'][split_name] = split_stats

    # Procesare totală
    for segment in all_segments:
        stats['total']['segments'] += 1
        stats['total']['duration_seconds'] += segment['duration']
        stats['total']['total_words'] += len(segment['text'].split())
        stats['total']['total_chars'] += len(segment['text'])
        stats['total']['durations'].append(segment['duration'])

        # Detectare sursă (v1 sau v2)
        if 'v1' in segment['audio_filepath']:
            source = 'v1'
        elif 'v2' in segment['audio_filepath']:
            source = 'v2'
        else:
            source = 'unknown'

        stats['by_source'][source]['segments'] += 1
        stats['by_source'][source]['duration'] += segment['duration']
        stats['by_source'][source]['words'] += len(segment['text'].split())

        # Min/Max durată
        if segment['duration'] < stats['total']['min_duration']:
            stats['total']['min_duration'] = segment['duration']
        if segment['duration'] > stats['total']['max_duration']:
            stats['total']['max_duration'] = segment['duration']

    # Calculare medie și ore
    stats['total']['duration_hours'] = stats['total']['duration_seconds'] / 3600
    stats['total']['avg_duration'] = (
        stats['total']['duration_seconds'] / stats['total']['segments']
        if stats['total']['segments'] > 0 else 0
    )
    stats['total']['avg_words_per_segment'] = (
        stats['total']['total_words'] / stats['total']['segments']
        if stats['total']['segments'] > 0 else 0
    )

    # Identificare segmente problematice
    stats['problematic'] = {
        'too_short': [s for s in all_segments if s['duration'] < 1],
        'too_long': [s for s in all_segments if s['duration'] > 15],
        'very_long': [s for s in all_segments if s['duration'] > 20]
    }

    return stats


def print_statistics(stats):
    """Afișează statisticile într-un format citibil"""

    print("\n" + "="*80)
    print("📊 STATISTICI DATASET FINAL")
    print("="*80)

    # Statistici generale
    print("\n📈 STATISTICI GENERALE")
    print("─"*80)
    print(f"Total segmente:           {stats['total']['segments']}")
    print(f"Total durată:             {stats['total']['duration_seconds']:.2f}s "
          f"({stats['total']['duration_hours']:.2f}h)")
    print(f"Total cuvinte:            {stats['total']['total_words']:,}")
    print(f"Total caractere:          {stats['total']['total_chars']:,}")
    print(f"\nDurată medie/segment:     {stats['total']['avg_duration']:.2f}s")
    print(f"Durată minimă:            {stats['total']['min_duration']:.2f}s")
    print(f"Durată maximă:            {stats['total']['max_duration']:.2f}s")
    print(f"Cuvinte medii/segment:    {stats['total']['avg_words_per_segment']:.1f}")

    # Distribuție pe split-uri
    print("\n📊 DISTRIBUȚIE TRAIN/VAL/TEST")
    print("─"*80)
    print(f"{'Split':<10} {'Segmente':<12} {'Procent':<10} {'Durată (h)':<12} {'Cuvinte':<12}")
    print("─"*80)

    for split_name in ['train', 'val', 'test']:
        if split_name in stats['by_split']:
            s = stats['by_split'][split_name]
            percent = (s['segments'] / stats['total']['segments'] * 100)
            print(f"{split_name:<10} {s['segments']:<12} {percent:>6.1f}%    "
                  f"{s['duration_hours']:>8.3f}h    {s['total_words']:>8,}")

    # Distribuție pe surse
    print("\n📚 DISTRIBUȚIE PE SURSE")
    print("─"*80)
    print(f"{'Sursă':<10} {'Segmente':<12} {'Durată (min)':<15} {'Cuvinte':<12}")
    print("─"*80)

    for source, data in sorted(stats['by_source'].items()):
        duration_min = data['duration'] / 60
        print(f"{source:<10} {data['segments']:<12} {duration_min:>11.2f}min    "
              f"{data['words']:>8,}")

    # Segmente problematice
    print("\n⚠️  SEGMENTE PROBLEMATICE")
    print("─"*80)
    print(f"Segmente < 1s:            {len(stats['problematic']['too_short'])}")
    print(f"Segmente > 15s:           {len(stats['problematic']['too_long'])}")
    print(f"Segmente > 20s:           {len(stats['problematic']['very_long'])}")

    if stats['problematic']['too_long']:
        print(f"\n⚠️  Segmente > 15s (ar putea cauza probleme la antrenare):")
        for seg in stats['problematic']['too_long'][:5]:
            print(f"   - {seg['audio_filepath']}: {seg['duration']:.2f}s")
        if len(stats['problematic']['too_long']) > 5:
            print(f"   ... și încă {len(stats['problematic']['too_long']) - 5} segmente")

    print("\n" + "="*80 + "\n")


def save_statistics_to_file(stats, output_file):
    """Salvează statisticile într-un fișier JSON"""
    # Convertește durations list în statistici sumare (pentru a reduce dimensiunea)
    stats_copy = dict(stats)
    stats_copy['total'] = dict(stats['total'])
    del stats_copy['total']['durations']  # Lista e prea mare pentru JSON

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(stats_copy, f, indent=2, ensure_ascii=False)

    print(f"✅ Statistici salvate în: {output_file}")


def generate_markdown_summary(stats):
    """Generează un rezumat în format Markdown"""
    md = "# 📊 Statistici Dataset Final\n\n"
    md += "## Sumar General\n\n"
    md += f"- **Total segmente**: {stats['total']['segments']}\n"
    md += f"- **Total durată**: {stats['total']['duration_hours']:.2f} ore "
    md += f"({stats['total']['duration_seconds']:.0f} secunde)\n"
    md += f"- **Total cuvinte**: {stats['total']['total_words']:,}\n"
    md += f"- **Durată medie/segment**: {stats['total']['avg_duration']:.2f}s\n\n"

    md += "## Distribuție Train/Val/Test\n\n"
    md += "| Split | Segmente | Procent | Durată (h) | Cuvinte |\n"
    md += "|-------|----------|---------|------------|----------|\n"

    for split_name in ['train', 'val', 'test']:
        if split_name in stats['by_split']:
            s = stats['by_split'][split_name]
            percent = (s['segments'] / stats['total']['segments'] * 100)
            md += f"| {split_name} | {s['segments']} | {percent:.1f}% | "
            md += f"{s['duration_hours']:.3f} | {s['total_words']:,} |\n"

    md += "\n## Distribuție pe Surse\n\n"
    md += "| Sursă | Segmente | Durată (min) | Cuvinte |\n"
    md += "|-------|----------|--------------|----------|\n"

    for source, data in sorted(stats['by_source'].items()):
        duration_min = data['duration'] / 60
        md += f"| {source} | {data['segments']} | {duration_min:.2f} | {data['words']:,} |\n"

    md += "\n## Observații\n\n"
    md += f"- Durată minimă segment: {stats['total']['min_duration']:.2f}s\n"
    md += f"- Durată maximă segment: {stats['total']['max_duration']:.2f}s\n"
    md += f"- Segmente < 1s: {len(stats['problematic']['too_short'])}\n"
    md += f"- Segmente > 15s: {len(stats['problematic']['too_long'])}\n"

    return md


if __name__ == "__main__":
    print("🚀 Calculare statistici...")

    stats = calculate_statistics(MANIFESTS)
    print_statistics(stats)

    # Salvează statistici JSON
    json_output = os.path.join(PROJECT_ROOT, "src", "data", "docs", "statistics.json")
    save_statistics_to_file(stats, json_output)

    # Generează rezumat Markdown
    md_summary = generate_markdown_summary(stats)
    md_output = os.path.join(PROJECT_ROOT, "src", "data", "docs", "STATISTICI_DATASET.md")
    with open(md_output, 'w', encoding='utf-8') as f:
        f.write(md_summary)

    print(f"✅ Rezumat Markdown salvat în: {md_output}")
    print("\n💡 Folosește aceste date pentru DATASET_FINAL.md și RAPORT_PREPROCESARE.md")
