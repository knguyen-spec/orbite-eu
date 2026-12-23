"""Themes and search over the 2027 campaign measures.

Supervised: TF-IDF + logistic regression learns ten themes from labelled measures.
Unsupervised: NMF finds topics without labels, to spot subjects our themes miss.
Search: the retrieval half of a RAG system. It returns sourced measures and writes nothing itself.

    python -m orbite.themes     # retest everything and rewrite data/model_card.json
"""
import csv
import json
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
from sklearn.decomposition import NMF
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, normalized_mutual_info_score
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
from sklearn.pipeline import make_pipeline, make_union

DATA = Path(__file__).resolve().parents[1] / "data"
STOP = """au aux avec ce ces cet cette dans de des du elle en et eux il ils je la le les leur leurs lui ma mais me même mes moi mon ne nos notre
nous on ou par pas pour qu que qui sa se ses si son sur ta te tes toi ton tu un une vos votre vous est sont être plus sans sous entre chaque tout
toute tous toutes ans an md milliards euros ne non dont comme aussi selon jusqu afin vers dès""".split()


def read(name: str) -> list[dict]:
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def words(**kw) -> TfidfVectorizer:
    return TfidfVectorizer(strip_accents="unicode", sublinear_tf=True, token_pattern=r"(?u)\b[^\W\d]{2,}\b",
                           stop_words=[s for s in TfidfVectorizer(strip_accents="unicode").build_analyzer()(" ".join(STOP))], **kw)


def classifier():
    chars = TfidfVectorizer(strip_accents="unicode", analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, min_df=2)
    return make_pipeline(make_union(words(), chars), LogisticRegression(C=10, class_weight="balanced", max_iter=3000))


@lru_cache(1)
def fitted():
    t = read("texts.csv")
    return classifier().fit([r["text"] for r in t], [r["theme"] for r in t])


def theme(text: str, unsure: float = 0.35) -> tuple[str, float]:
    """Best theme and its score. Below `unsure` it says so instead of guessing."""
    m = fitted()
    p = m.predict_proba([text])[0]
    return (str(m.classes_[p.argmax()]) if p.max() >= unsure else "Not sure"), float(p.max())


def topics(k: int = 10, top: int = 6) -> tuple[np.ndarray, list[list[str]]]:
    v = words(min_df=3, max_df=0.2)
    x = v.fit_transform([r["text"] for r in read("texts.csv")])
    n = NMF(k, init="nndsvd", max_iter=600, random_state=0)
    w, names = n.fit_transform(x), v.get_feature_names_out()
    return w.argmax(1), [[str(names[j]) for j in c.argsort()[::-1][:top]] for c in n.components_]


@lru_cache(1)
def index():
    t = [r["text"] for r in read("texts.csv")]
    v = make_union(words(), TfidfVectorizer(strip_accents="unicode", analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True))
    return v, v.fit_transform(t)


def search(query: str, k: int = 5, floor: float = 0.2) -> list[tuple[int, float]]:
    """Rows of texts.csv closest to the query, or an empty list when nothing is close enough."""
    if not re.search(r"\w{3}", query):
        return []
    v, x = index()
    s = (x @ v.transform([query]).T).toarray().ravel() / 2
    return [(int(i), float(s[i])) for i in s.argsort()[::-1][:k] if s[i] >= floor]


def evaluate() -> dict:
    t, q = read("texts.csv"), read("rewordings.csv")
    x, y, g = [r["text"] for r in t], np.array([r["theme"] for r in t]), [r["candidate"] for r in t]
    p = cross_val_predict(classifier(), x, y, groups=g, cv=LeaveOneGroupOut())
    base = np.array([max(set(y[[h != c for h in g]]), key=list(y[[h != c for h in g]]).count) for c in g])
    ranks = [[i for i, _ in search(r["query"], 5, 0)] for r in q]
    gold = [int(r["row"]) for r in q]
    off = ["Quelle est la recette de la tarte aux pommes ?", "Qui a gagné la Coupe du monde en 2018 ?", "Météo à Lyon demain",
           "Comment réparer un vélo ?", "Meilleur film de l'année", "Horaires du musée du Louvre", "Traduire bonjour en japonais", "Résultat du match PSG OM",
           "Comment planter des tomates sur un balcon ?", "Quel âge a Zinédine Zidane ?", "Trouver un hôtel pas cher à Rome", "Mon ordinateur ne démarre plus",
           "Paroles d'une chanson de Noël", "Distance entre la Terre et la Lune", "Comment nouer une cravate", "Quel chien adopter en appartement ?",
           "Recette de pâte à crêpes", "Qui a peint la Joconde ?"]
    return {"texts": len(x), "themes": len(set(y)),
            "supervised": {"test": "train on seven candidates, test on the eighth, eight times", "accuracy": round(accuracy_score(y, p), 3),
                           "macro_f1": round(f1_score(y, p, average="macro"), 3), "baseline_accuracy": round(accuracy_score(y, base), 3),
                           "f1_by_theme": {k: round(float(f1_score(y == k, p == k)), 2) for k in sorted(set(y))}},
            "unsupervised": {"test": "NMF topics compared with the labels it never saw", "nmi": round(normalized_mutual_info_score(y, topics()[0]), 3)},
            "search": {"test": "find the original measure from its plain-language rewording", "questions": len(q),
                       "top1": round(float(np.mean([r[0] == a for r, a in zip(ranks, gold)])), 3),
                       "top5": round(float(np.mean([a in r for r, a in zip(ranks, gold)])), 3),
                       "off_topic_refused": f"{sum(not search(o) for o in off)}/{len(off)}",
                       "real_questions_refused": f"{sum(not search(r['query']) for r in q)}/{len(q)}"}}


if __name__ == "__main__":
    card = evaluate()
    (DATA / "model_card.json").write_text(json.dumps(card, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(card, ensure_ascii=False, indent=2))
    for row in topics()[1]:
        print("  topic:", ", ".join(row))
