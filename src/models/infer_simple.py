import torch
import json
import random
from custom_asr import ConvBiGRUCTC, LogMelFeatureExtractor, ctc_greedy_decode, load_training_bundle
from custom_asr.data import load_audio_mono

# 1. Configurare
MANIFEST_PATH = "src/data/manifests/test_manifest.jsonl"
MODEL_DIR = "models/custom_ctc_asr"
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# 2. Alegere fișier random din manifest
with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
    lines = f.readlines()
    random_entry = json.loads(random.choice(lines))

AUDIO_PATH = random_entry["audio_filepath"]
REFERENCE_TEXT = random_entry["text"]

# 3. Încărcare model
bundle = load_training_bundle(MODEL_DIR, map_location=device)
cfg = bundle["config"]
tokenizer = bundle["tokenizer"]

model = ConvBiGRUCTC(
    n_mels=cfg["features"]["n_mels"],
    vocab_size=tokenizer.size,
    hidden_size=cfg["model"]["hidden_size"],
    num_layers=cfg["model"]["num_layers"]
).to(device)
model.load_state_dict(bundle["model_state"])
model.eval()

# 4. Procesare Audio
extractor = LogMelFeatureExtractor(
    sample_rate=cfg["features"]["sample_rate"],
    n_fft=cfg["features"]["n_fft"],
    hop_length=cfg["features"]["hop_length"],
    win_length=cfg["features"]["win_length"],
    n_mels=cfg["features"]["n_mels"]
)

waveform = load_audio_mono(AUDIO_PATH, cfg["features"]["sample_rate"])
features = extractor.extract(waveform)

# Normalizare
mean = torch.tensor(bundle["feature_stats"]["mean"]).unsqueeze(1)
std = torch.tensor(bundle["feature_stats"]["std"]).unsqueeze(1)
features = (features - mean) / std

# 5. Inferență și Afișare
with torch.no_grad():
    logits, out_lens = model(features.unsqueeze(0).to(device), torch.tensor([features.shape[1]]))
    prediction = ctc_greedy_decode(logits, out_lens, tokenizer)[0]

print(f"\n--- TEST RANDOM ---")
print(f"Fișier: {AUDIO_PATH}")
print(f"Referință: {REFERENCE_TEXT}")
print(f"Predicție: {prediction}")