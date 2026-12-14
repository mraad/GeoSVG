import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def planning_prompt(facts, duration=40):
    return f"""Plan four shots for this map. {facts["question"]}
Follow this layer order: {", ".join(facts["layers"])}.
Choose the matching fact ID for each layer. Use every ID once.
{json.dumps(facts["claims"], sort_keys=True)}
Give each shot 8 to 12 whole seconds. Total exactly {duration} seconds.
Choose four strictly ascending MIDI integers from 36 to 72 for each chord.
Return a JSON array only. Each item must have exactly these keys:
{{"fact":"id","seconds":10,"chord":[38,45,53,64]}}"""


def complete(content, effort, port=18445, *, schema=None):
    limit = 512 if effort == "off" else 4096
    payload = {
        "model": "geosvg",
        "messages": [{"role": "user", "content": content}],
        "temperature": 0,
        "max_tokens": limit,
        "reasoning_effort": "none" if effort == "off" else effort,
    }
    if schema is not None:
        payload["response_format"] = {
            "type": "json_schema",
            "json_schema": {"name": "geosvg_result", "strict": True, "schema": schema},
        }
    req = Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(req, timeout=900) as res:
            response = json.load(res)
    except HTTPError as err:
        raise RuntimeError(err.read().decode()[:400]) from err
    try:
        choice = response["choices"][0]
        answer = choice["message"]["content"] or ""
        if not isinstance(answer, str) or "finish_reason" not in choice:
            raise ValueError("Invalid model response.")
    except (IndexError, KeyError, TypeError) as error:
        raise ValueError("Missing model response.") from error
    if "<think>" in answer:
        raise ValueError("The server did not separate reasoning.")
    return response
