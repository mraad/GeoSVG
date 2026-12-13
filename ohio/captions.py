from transformers import AutoModelForCausalLM, AutoTokenizer

name = "Qwen/Qwen3-4B-Instruct-2507"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype="auto").to("cuda")
prompt = """Write three short standalone captions for an Adams County, Ohio road safety map.
One sentence per line, no headings, maximum 13 words per line. Use plain English.
1. Reported crashes fell from 561 in 2020 to 418 in 2024.
2. Severe crashes peaked at 36 in 2024.
3. State Route 41 had the most severe crashes among seven highlighted routes (20).
Use counts only, never infer risk, trends outside these years or causation."""
chat = tok.apply_chat_template([dict(role="user", content=prompt)], tokenize=False, add_generation_prompt=True)
inputs = tok(chat, return_tensors="pt").to(model.device)
tokens = model.generate(**inputs, max_new_tokens=160, do_sample=False)
print(tok.decode(tokens[0, inputs.input_ids.shape[1]:], skip_special_tokens=True))
