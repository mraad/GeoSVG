"""Check measures that can be recovered from the published map layers."""

from collections import Counter


def check(case, data, facts):
    if case == "ohio":
        years = data["annual"]
        totals = [
            [str(y), n, s]
            for y, n, s in [
                (2020, 561, 28),
                (2021, 539, 30),
                (2022, 466, 24),
                (2023, 499, 28),
                (2024, 418, 36),
            ]
        ]
        roads = data["routes"]
        ok = (
            years == totals
            and len(roads) == 7
            and roads[0] == ["State Rte 41", 20]
            and sum(r[1] for r in roads) == 78
            and sum(r[2] for r in years) == 146
        )
    elif case == "northsea":
        years = data["years"]
        ok = (
            len(years["unknown"]) == 1966
            and sum(map(len, years.values())) == 9299
            and len(data["nearby"]) == 2
            and data["gas"]
            and data["other"]
        )
    elif case == "naperville":
        paths = data["paths"]
        risk = paths["High"].count("M") + paths["Extreme"].count("M")
        ok = (
            risk == 835
            and facts["claims"]["risk"].startswith(f"{risk} segments ")
            and paths["near"].count("M") == 9
            and len(data["loggers"]) == 7
            and len(data["reports"]) == 5
            and all(
                day.startswith("2026-07") and dist <= 250
                for _, _, day, dist in data["reports"]
            )
        )
    elif case == "ergis":
        leases = data["leases"]
        matched = [l for l in leases if l["gap"] is not None]
        links = Counter(i for l in matched for i in l["ids"])
        oil = data["oil"]
        complete = [row for row in oil if None not in row]
        ok = (
            len(leases) == 61
            and len(matched) == 17
            and all(l["gap"] <= 5000 for l in matched)
            and sum(links.values()) == 21
            and max(links.values()) == 11
            and set(links) == set(range(8))
            and len(oil) == 8
            and all(len(r) == 3 for r in oil)
            and [sum(v is not None for v in col) for col in zip(*oil)] == [3, 5, 8]
            and [sum(v for v in col if v is not None) for col in zip(*oil)]
            == [46672, 307994, 608847]
            and len(complete) == 3
            and list(map(sum, zip(*complete))) == [46672, 38376, 32781]
        )
    else:
        raise ValueError("Unknown snapshot.")
    if not ok:
        raise ValueError(f"Review the {case} data and facts before rendering.")
