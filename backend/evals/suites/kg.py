"""
Knowledge-graph eval:
  1. Triple extraction vs hand-labelled (subject, predicate-lemma, object) gold.
       strict = subject + object + predicate; loose = subject + object (direction-sensitive).
  2. Entity resolution: mention pairs that must / must not merge into one node.
"""
from __future__ import annotations

from agents.knowledge_graph import KnowledgeGraph, extract_triples, normalize_name
from evals.metrics import prf

# (sentence, [(subject, predicate_lemma, object), ...])
TRIPLES = [
    ("Apple acquired Beats Electronics in 2014.", [("Apple", "acquire", "Beats Electronics")]),
    ("Microsoft acquired GitHub for $7.5 billion.", [("Microsoft", "acquire", "GitHub")]),
    ("Google launched Android in 2008.", [("Google", "launch", "Android")]),
    ("Tesla builds electric cars in Fremont.", [("Tesla", "build", "Fremont")]),
    ("Amazon hired Andy Jassy as chief executive.", [("Amazon", "hire", "Andy Jassy")]),
    ("Satya Nadella leads Microsoft.", [("Satya Nadella", "lead", "Microsoft")]),
    ("Sundar Pichai runs Google.", [("Sundar Pichai", "run", "Google")]),
    ("Elon Musk founded SpaceX in 2002.", [("Elon Musk", "found", "SpaceX")]),
    ("Meta bought Instagram in 2012.", [("Meta", "buy", "Instagram")]),
    ("Netflix competes with Disney in streaming.", [("Netflix", "compete with", "Disney")]),
    ("Uber partnered with Waymo on autonomous rides.", [("Uber", "partner with", "Waymo")]),
    ("Nvidia supplies chips to Microsoft.", [("Nvidia", "supply to", "Microsoft")]),
    ("OpenAI released ChatGPT in November 2022.", [("OpenAI", "release", "ChatGPT")]),
    ("Samsung manufactures memory chips in South Korea.", [("Samsung", "manufacture", "South Korea")]),
    ("Spotify acquired Podz in 2021.", [("Spotify", "acquire", "Podz")]),
    ("IBM sold its PC division to Lenovo.", [("IBM", "sell to", "Lenovo")]),
    ("Instagram was acquired by Facebook.", [("Facebook", "acquire", "Instagram")]),
    ("WhatsApp was bought by Meta in 2014.", [("Meta", "buy", "WhatsApp")]),
    ("The merger was approved by the European Commission.", []),
    ("YouTube was founded by Steve Chen and Chad Hurley.", [("Steve Chen", "found", "YouTube"), ("Chad Hurley", "found", "YouTube")]),
    ("Tim Cook, CEO of Apple, spoke in Cupertino.", [("Tim Cook", "ceo of", "Apple")]),
    ("Jensen Huang, the CEO of Nvidia, announced a new chip.", [("Jensen Huang", "ceo of", "Nvidia")]),
    ("Anthropic develops Claude.", [("Anthropic", "develop", "Claude")]),
    ("Toyota invested in Joby Aviation.", [("Toyota", "invest in", "Joby Aviation")]),
    ("Walmart operates stores in Mexico.", [("Walmart", "operate", "Mexico")]),
    ("Oracle bought Sun Microsystems in 2010.", [("Oracle", "buy", "Sun Microsystems")]),
    ("Salesforce acquired Slack for $27.7 billion.", [("Salesforce", "acquire", "Slack")]),
    ("Adobe announced Firefly.", [("Adobe", "announce", "Firefly")]),
    ("Boeing supplies aircraft to Emirates.", [("Boeing", "supply to", "Emirates")]),
    ("Siemens partnered with Bosch on smart appliances.", [("Siemens", "partner with", "Bosch")]),
]

# (mention A, type A, mention B, type B, should_merge)
RESOLUTION = [
    ("Apple Inc.", "ORG", "Apple", "ORG", True),
    ("Microsoft Corporation", "ORG", "Microsoft", "ORG", True),
    ("Tim Cook", "PERSON", "Cook", "PERSON", True),
    ("Satya Nadella", "PERSON", "Nadella", "PERSON", True),
    ("International Business Machines", "ORG", "IBM", "ORG", True),
    ("Alphabet Inc.", "ORG", "Alphabet", "ORG", True),
    ("Apple", "ORG", "Apple Music", "PRODUCT", False),
    ("Google", "ORG", "Google Cloud", "PRODUCT", False),
    ("Tim Cook", "PERSON", "Tim Hortons", "ORG", False),
    ("John Smith", "PERSON", "Jane Smith", "PERSON", False),
    ("Amazon", "ORG", "Amazon River", "LOC", False),
    ("Meta Platforms", "ORG", "Meta", "ORG", True),
]


def _match(a: str, b: str) -> bool:
    a, b = normalize_name(a), normalize_name(b)
    return bool(a and b) and (a == b or a in b or b in a)


def run(limit=None) -> dict:
    cases = TRIPLES[:limit] if limit else TRIPLES
    s_tp = s_fp = s_fn = l_tp = l_fp = l_fn = 0
    misses, spurious = [], []
    for sent, gold in cases:
        pred = [(t.subject, t.predicate, t.object) for t in extract_triples(sent)]
        used = set()
        s_hit = l_hit = 0
        for g in gold:
            loose = next((i for i, p in enumerate(pred) if i not in used and _match(g[0], p[0]) and _match(g[2], p[2])), None)
            strict = next((i for i, p in enumerate(pred) if _match(g[0], p[0]) and _match(g[2], p[2])
                           and p[1].split()[0] == g[1].split()[0] and (len(g[1].split()) == 1 or p[1] == g[1])), None)
            if loose is not None:
                l_hit += 1; used.add(loose)
            else:
                misses.append({"sentence": sent, "gold": g, "pred": pred})
            if strict is not None:
                s_hit += 1
        s_tp += s_hit; s_fn += len(gold) - s_hit
        l_tp += l_hit; l_fn += len(gold) - l_hit
        s_fp += max(len(pred) - s_hit, 0); l_fp += max(len(pred) - l_hit, 0)
        if len(pred) > l_hit:
            spurious.append({"sentence": sent, "pred": [p for i, p in enumerate(pred) if i not in used]})

    strict, loose = prf(s_tp, s_fp, s_fn), prf(l_tp, l_fp, l_fn)

    correct = 0
    res_rows = []
    for a, ta, b, tb, should in RESOLUTION:
        kg = KnowledgeGraph()
        ia, ib = kg._upsert_node(a, ta), kg._upsert_node(b, tb)
        merged = ia == ib
        correct += merged == should
        res_rows.append({"a": a, "b": b, "expected_merge": should, "merged": merged})

    return {
        "dataset": f"Hand-labelled sentences ({len(cases)}) + {len(RESOLUTION)} entity-resolution pairs",
        "n": len(cases),
        "metrics": {
            "triple_f1_strict": strict["f1"], "triple_precision_strict": strict["precision"], "triple_recall_strict": strict["recall"],
            "triple_f1_loose": loose["f1"], "triple_precision_loose": loose["precision"], "triple_recall_loose": loose["recall"],
            "entity_resolution_accuracy": round(correct / len(RESOLUTION), 4),
        },
        "tables": {"strict": strict, "loose": loose, "resolution": res_rows, "misses": misses[:15], "spurious": spurious[:10]},
        "notes": ["Rule-based dependency extraction on en_core_web_sm; strict = subject+object+predicate lemma.",
                  "Single-sentence gold, so cross-sentence coreference is not exercised."],
    }
