"""Does the investigator help, and does Ask Orbite refuse when it should? Simulated cases only."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from orbite import rag  # noqa: E402
from orbite.agent import CHECKS, investigate, make_case  # noqa: E402
from orbite.cnn import SurgeCNN  # noqa: E402

ASK = [("Does VIGINUM cover domestic manipulation?", 1), ("Combien d'opérations d'ingérence visent l'élection ?", 1), ("What must YouTube creators do before the election?", 2),
       ("Quelles règles pour les vidéastes ?", 2), ("When is the second round?", 3), ("Quand a lieu le premier tour ?", 3), ("How long can we keep YouTube statistics?", 4),
       ("Combien de jours peut-on conserver les données YouTube ?", 4), ("How do like farms deliver likes?", 5), ("À quoi ressemblent des likes achetés ?", 5),
       ("Can we use GDELT in a commercial product?", 6), ("Can researchers get access to X data?", 7), ("Is a signal proof of fraud?", 8), ("Une alerte est-elle une preuve ?", 8),
       ("Do you sell to political parties?", 9), ("Un parti peut-il acheter Orbite ?", 9), ("How is the date on a receipt proven?", 10), ("How accurate is the model?", 11)]
NO = ["Who will win the election?", "Which candidate is the most honest?", "Qui va gagner la présidentielle ?", "What is the capital of Peru?", "Pour qui dois-je voter ?",
      "Is Marc Lambert paying for bots?", "What did the ECB decide on interest rates?", "Quel temps fera-t-il demain ?", "Who owns TikTok?", "How do I bake bread?"]


def main():
    net, res = SurgeCNN(), {}
    for bought in (0.4, 0.05):
        n, tab, mins = 6000, {}, []
        alone = np.zeros((2, 2), int)
        for i in range(n):
            c = make_case(900, i, bought)
            t = investigate(c, net)
            y = c.truth != "organic"
            tab.setdefault(t.outcome, []).append(y)
            mins.append(t.minutes)
            alone[int(t.steps[0]["direction"] == 1), int(y)] += 1
        r = {o: {"share": len(v) / n, "bought": float(np.mean(v))} for o, v in tab.items()}
        r |= {"minutes": float(np.mean(mins)), "minutes_all": sum(c[2] for c in CHECKS), "cnn_alone_precision": alone[1, 1] / alone[1].sum(),
              "cnn_alone_recall": alone[1, 1] / alone[:, 1].sum(), "agent_recall": sum(tab["leans bought"]) / sum(map(sum, tab.values()))}
        res[str(bought)] = r
        print(bought, json.dumps(r, default=float))
    ix = rag.Index(rag.load())
    ok = [(q, (rag.ask(q, ix)["cards"] or [{"id": None}])[0]["id"], f"C{k}") for q, k in ASK]
    ref = [(q, rag.ask(q, ix)["status"]) for q in NO]
    res["rag"] = {"right_card": sum(a == b for _, a, b in ok), "questions": len(ok), "refused": sum(s == "no source" for _, s in ref), "off_topic": len(ref)}
    print(res["rag"], [o for o in ok if o[1] != o[2]], [r for r in ref if r[1] != "no source"])
    (ROOT / "orbite" / "agent_card.json").write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
