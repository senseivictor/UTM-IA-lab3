import random

individual_manifests_root = "src/data/manifests/individual/"
generated_manifests_root = "src/data/manifests/"

def split_manifests(input_files, train_p=0.8, val_p=0.1):
    all_lines = []
    
    # 1. Colectăm toate liniile din toate manifestele (v1, v2, etc.)
    for file in input_files:
        with open(individual_manifests_root + file, 'r', encoding='utf-8') as f:
            all_lines.extend(f.readlines())
    
    # 2. Amestecăm datele (Randomize)
    # IMPORTANT: Fără asta, modelul ar putea primi doar Ion Creangă la început 
    # și doar Matematică la sfârșit, ceea ce strică antrenarea.
    random.shuffle(all_lines)
    
    # 3. Calculăm pragurile
    total = len(all_lines)
    train_idx = int(total * train_p)
    val_idx = int(total * (train_p + val_p))
    
    # 4. Împărțim liniile
    train_data = all_lines[:train_idx]
    val_data = all_lines[train_idx:val_idx]
    test_data = all_lines[val_idx:]
    
    # 5. Salvăm fișierele noi
    datasets = {
        "train_manifest.jsonl": train_data,
        "val_manifest.jsonl": val_data,
        "test_manifest.jsonl": test_data
    }
    
    for filename, data in datasets.items():
        with open(generated_manifests_root + filename, 'w', encoding='utf-8') as f:
            for line in data:
                f.write(line)
        print(f"✅ Creat {filename} cu {len(data)} segmente.")

if __name__ == "__main__":
    # Pune aici lista cu manifestele generate de tine
    manifeste_input = ["v1_manifest.jsonl", "v2_manifest.jsonl"]
    split_manifests(manifeste_input)