from transformers import AutoModelForCausalLM, AutoTokenizer

name = "Qwen/Qwen3-Coder-30B-A3B-Instruct"
prompt = """Direct a restrained cinematic road safety documentary for Adams County, Ohio.
Return ONLY JSON. Design a dark high contrast map and editorial graphics, with a
dramatic instrumental score that respects those affected. Choose visually distinct
accents for serious injury, fatal crashes, and route highlights. Write specific,
plain English headlines, no speculation, no invented causes, no sensationalism.
Four shots in order. 1. Total reported crashes by year 2020–24: 561,539,466,499,418.
2. Severe crashes by year: 28,30,24,28,36. Five years: 26 fatal crashes and 120
suspected serious injury crashes. 3. Seven High Injury Network records account
for 78 of 146 severe crashes (53%). 4. State Route 41 leads those seven with
20 severe crashes across all five years. Counts are crashes, never casualties.
For each shot choose duration 6–10 whole seconds, one headline up to 32 characters,
one sentence of up to 63 characters, one musical chord of four ascending MIDI
notes from 36 to 76, one camera move (hold, push or pull), and chart style
(bars or line for shots 1 and 2, ranked bars for shot 3, number for shot 4).
Schema: {"palette":{"background":"#......","road":"#......","serious":"#......",
"fatal":"#......","route":"#......"},"shots":[{"seconds":8,"headline":"...",
"caption":"...","chord":[38,45,53,64],"move":"hold","chart":"bars"}]}"""
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype="auto").to("cuda")
chat = tok.apply_chat_template([dict(role="user",content=prompt)], tokenize=False, add_generation_prompt=True)
inputs = tok(chat,return_tensors="pt").to(model.device)
tokens = model.generate(**inputs,max_new_tokens=1100,do_sample=False)
print(tok.decode(tokens[0,inputs.input_ids.shape[1]:],skip_special_tokens=True))
