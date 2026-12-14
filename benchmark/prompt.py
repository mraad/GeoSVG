import json


def planning_prompt(facts):
    return f"""Plan four shots for this map. {facts["question"]}
Follow this layer order: {", ".join(facts["layers"])}.
Choose the matching fact ID for each layer. Use every ID once.
{json.dumps(facts["claims"], sort_keys=True)}
Give each shot 8 to 12 whole seconds. Total exactly 40 seconds.
Choose four strictly ascending MIDI integers from 36 to 72 for each chord.
Return a JSON array only. Each item must have exactly these keys:
{{"fact":"id","seconds":10,"chord":[38,45,53,64]}}"""
