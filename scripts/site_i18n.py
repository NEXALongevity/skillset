"""Compile localised web editions without modifying the executable Skill sources."""
import csv
import json
import re
from html import escape
from pathlib import Path

from guide_i18n import guide_labels
from i18n_data import GUIDE_COUNTRIES, UI_I18N
from playground_i18n import playground_labels
from trace_data import TRACE_CASES
from trace_i18n import trace_labels

LOCALES = Path(__file__).with_name("locales")
HAN = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")


def validate_edition(entry, count):
    title, purpose, when, inputs, steps, output, limits, examples = entry
    if not isinstance(steps, list) or not steps or len(examples) != count:
        raise ValueError("Incomplete steps or examples")
    strings = [title, purpose, when, inputs, *steps, output, limits]
    for name, request, response in examples:
        strings.extend((name, request, response))
    if any(not isinstance(item, str) or not item.strip() for item in strings):
        raise ValueError("Missing text")


def translations(skills, by_dir, cities, ids, visa):
    labels = {lang: dict(data) for lang, data in UI_I18N.items()}
    with (LOCALES / "site.psv").open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="|"):
            for lang, data in labels.items():
                data[row["key"]] = row[lang]
    for group in (guide_labels(visa, GUIDE_COUNTRIES), trace_labels(TRACE_CASES), playground_labels()):
        for lang in labels:
            labels[lang].update(group[lang])

    counts = {"skill_count": len(skills), "hospitals": len(ids), "cities": len(cities),
              "records": sum(map(len, by_dir.values()))}
    for lang, data in labels.items():
        for key, value in data.items():
            if not value:
                raise ValueError(f"Missing label {lang}/{key}")
            for token, number in counts.items():
                value = value.replace("{" + token + "}", str(number))
            data[key] = value
        for rows in by_dir.values():
            for row in rows:
                # Preserve international institutional names rather than inventing legal names.
                data["hospital_" + row["id"]] = row["name_zh" if lang == "zh" else "name_en"]
        editions = json.loads((LOCALES / f"skills.{lang}.json").read_text(encoding="utf-8"))
        expected = {s["name"] for s in skills}
        if set(editions) != expected:
            raise ValueError(f"Missing or obsolete {lang} editions: {expected ^ set(editions)}")
        for skill in skills:
            slug = skill["name"]
            entry = editions[slug]
            try:
                validate_edition(entry, len(list((skill["dir"] / "examples").glob("*.md"))))
                if lang != "zh" and HAN.search(json.dumps(entry, ensure_ascii=False)):
                    raise ValueError("Untranslated Chinese content")
            except (ValueError, TypeError) as exc:
                raise ValueError(f"{lang}/{slug}: {exc}") from exc
            skill.setdefault("editions", {})[lang] = entry
            data["skill_" + slug], data["purpose_" + slug] = entry[:2]
        if lang != "zh":
            for key, value in data.items():
                if HAN.search(value):
                    raise ValueError(f"Untranslated Chinese copy in {lang}/{key}")
    return labels


def input_fields(markdown):
    """Keep literal field identifiers from the original table in every edition."""
    match = re.search(r"^## 输入.*?\n(.*?)(?=^## )", markdown, re.M | re.S)
    if not match:
        return []
    fields = []
    for row in re.findall(r"^\|([^|]+)\|", match[1], re.M)[2:]:
        field = row.strip().replace(chr(96), "")
        if re.fullmatch(r"[a-z0-9_, /]+", field):
            fields.extend(re.split(r"\s*[,/]\s*", field))
    return fields


def reader(skill, labels, lang):
    _, _, when, inputs, steps, output, limits, examples = skill["editions"][lang]
    d = labels[lang]
    def heading(key):
        return f'<h2>{escape(d[key])}</h2>'

    fields = " ".join(f"<code>{escape(key)}</code>" for key in input_fields(skill["body"]))
    items = "".join(f"<li>{escape(text)}</li>" for text in steps)
    samples = "".join(
        f'<details class="ex"{" open" if i == 0 else ""}><summary>{escape(title)}</summary>'
        f'<div class="body"><strong>{escape(d["inputs"])}</strong><p>{escape(request)}</p>'
        f'<strong>{escape(d["output"])}</strong><p>{escape(response)}</p></div></details>'
        for i, (title, request, response) in enumerate(examples)
    )
    return (
        f'{heading("when")}<p>{escape(when)}</p>'
        f'{heading("inputs")}<p>{escape(inputs)}</p>'
        + (f'<div class="fields" dir="ltr">{fields}</div>' if fields else "")
        + f'{heading("steps")}<ol>{items}</ol>'
        f'{heading("output")}<p>{escape(output)}</p>'
        f'{heading("bounds")}<p>{escape(limits)}</p>'
        f'{heading("disclaimer")}<blockquote>{escape(d["footer_disc"])}</blockquote>'
        f'{heading("sk_examples_h2")}{samples}'
    )
