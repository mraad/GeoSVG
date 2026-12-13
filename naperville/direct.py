from transformers import AutoModelForCausalLM, AutoTokenizer

name = "Qwen/Qwen3-Coder-30B-A3B-Instruct"
prompt = """Direct an animated water utility atlas for Naperville survey 0012.
Give only JSON. Design a dark ink background, subdued pipe network, bright aqua
logger points, contrasting amber high risk and coral extreme risk segments.
Compose four expressive cinematic chords, each 4 ascending MIDI integers from
36 to 72. Keep a common tone and end quietly. Each shot needs seconds (integer
8 to 11), chord, a headline under 25 characters and caption under 60 characters.
1. Risk inventory of 4316 pipe records includes 397 High and 438 Extreme.
2. June 17 2025, seven loggers. One marked Leak Present, intensity 60.
3. Nine segments within 100 metres of flagged logger. None rated High or Extreme.
Nearest Extreme segment 131 metres away. Risk is not leak confirmation.
4. Five break reports within 250 metres, all in July 2026, after the survey.
Do not imply these reports prove the source of the 2025 reading.
Schema {"palette":{"background":"#......","pipe":"#......","logger":"#......","high":"#......","extreme":"#......"},"shots":[{"seconds":9,"headline":"...","caption":"...","chord":[38,45,53,64]}]}"""
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype="auto").to("cuda")
chat = tok.apply_chat_template([dict(role="user",content=prompt)], tokenize=False, add_generation_prompt=True)
inputs = tok(chat,return_tensors="pt").to(model.device)
tokens = model.generate(**inputs,max_new_tokens=1100,do_sample=False)
print(tok.decode(tokens[0,inputs.input_ids.shape[1]:],skip_special_tokens=True))
