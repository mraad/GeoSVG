from transformers import AutoModelForCausalLM, AutoTokenizer

name = "Qwen/Qwen3-Coder-30B-A3B-Instruct"
prompt = """Direct an animated lease atlas for eastern Montana and western North Dakota.
Return JSON only. Choose a dark ink background, subdued slate outlines, mint company land,
amber expiring competitor leases and bright coral for the matched group. Compose four
cinematic chords of 4 ascending MIDI integers from 36 to 72 with a gentle resolution.
Each shot needs seconds (integer 8 to 11), chord, headline under 24 characters
and caption under 54 characters. Dates are simulated for a workshop.
1. In the regional window, 61 competitor lease IDs expire Dec 14 2026 through Mar 13 2027.
2. 17 of those lease IDs fall within 5 km of company land. Eight distinct mapped shapes.
3. 21 lease and well pairs link to 8 distinct well IDs. Count each well only once a year.
4. Oil values present for 3 wells in 2023, 5 in 2024 and 8 in 2025. The same 3 wells
reported 46672, 38376 and 32781. Units unknown and 2025 may be partial. Never infer causes.
Schema {"palette":{"background":"#......","outline":"#......","company":"#......","expiry":"#......","matched":"#......"},"shots":[{"seconds":9,"headline":"...","caption":"...","chord":[38,45,53,64]}]}"""
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype="auto").to("cuda")
chat = tok.apply_chat_template([dict(role="user",content=prompt)], tokenize=False, add_generation_prompt=True)
inputs = tok(chat,return_tensors="pt").to(model.device)
tokens = model.generate(**inputs,max_new_tokens=1100,do_sample=False)
print(tok.decode(tokens[0,inputs.input_ids.shape[1]:],skip_special_tokens=True))
