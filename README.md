# ToolHoo ProductSearch fine-tuning

Customer ka sawal (Roman Urdu / English) + store catalog -> `ProductSearch` JSON (intent + filters).

Llama-3.2-1B-Instruct ko QLoRA (Unsloth) se Colab par fine-tune kiya aur GGUF banakar Ollama par local chalaya.

## Files

| File | Kaam |
|---|---|
| `schema.py` | prompt aur JSON format |
| `catalog.json` | store catalog (categories, brands, fields) |
| `data/train.jsonl` | 3,000 template se bane training examples |
| `train.ipynb` | Colab (T4) training aur GGUF export |
| `ask.py` | model se sawal poochhne ke liye |

## Chalane ka tareeqa

1. `train.ipynb` Colab par kholein, `data/train.jsonl` ko `train.jsonl` naam se upload karein, sab cells chalayein.
2. Download hui zip extract karke us folder mein: `ollama create toolhoo-ft -f Modelfile`
3. `Modelfile` mein `temperature 0` rakhein.
4. `pip install requests`, phir `python ask.py`
