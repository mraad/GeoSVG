from transformers import AutoModelForCausalLM, AutoTokenizer

name = "Qwen/Qwen3-Coder-30B-A3B-Instruct"
prompt = """Direct a four-shot animated atlas of the North Sea dataset and surrounding region.
Return only JSON. Give the ocean a very dark blue, land a muted slate and distinct
bright accents for dated wells, undated wells, discoveries and gas pipelines.
Compose four cinematic, consonant minor-key chords with a common tone and a quiet ending.
Each shot needs seconds (integer 8 to 11), chord (4 ascending MIDI integers 36 to 72),
headline (under 26 characters) and caption (under 62 characters). Use plain English.
1. Animate 7333 dated well records from 1935 to 2024. 1999 entries in the 1980s.
2. Reveal 1966 undated wells separately, including all 1910 Dutch records.
3. Snapshot of 1684 discoveries and 73 pipelines, 52 carrying gas. Dates unknown.
4. Well 15/9-20 S lies within Sleipner Øst near two gas lines. Proximity cannot prove connection.
Schema {"palette":{"sea":"#......","land":"#......","dated":"#......","undated":"#......","field":"#......","gas":"#......"},"shots":[{"seconds":9,"headline":"...","caption":"...","chord":[38,45,53,64]}]}"""
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype="auto").to("cuda")
chat = tok.apply_chat_template([dict(role="user",content=prompt)], tokenize=False, add_generation_prompt=True)
inputs = tok(chat,return_tensors="pt").to(model.device)
tokens = model.generate(**inputs,max_new_tokens=1100,do_sample=False)
print(tok.decode(tokens[0,inputs.input_ids.shape[1]:],skip_special_tokens=True))
