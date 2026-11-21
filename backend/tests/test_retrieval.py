from retrieval import HybridIndex, bm25_tokenize, chunk_text, rrf_fuse, split_sentences


# ── chunking ─────────────────────────────────────────────────────────────────

def test_split_sentences_keeps_decimals_together():
    s = split_sentences("Revenue was $4.2 million. Costs fell sharply. Done!")
    assert s == ["Revenue was $4.2 million.", "Costs fell sharply.", "Done!"]


def test_chunks_respect_budget_and_sentence_boundaries():
    text = " ".join(f"Sentence number {i} has exactly seven words here." for i in range(40))
    chunks = chunk_text(text, max_words=40, overlap=8)
    assert len(chunks) > 3
    assert all(len(c.split()) <= 40 + 8 for c in chunks)
    assert all(c.rstrip().endswith(".") for c in chunks)


def test_chunks_overlap_carries_context():
    text = " ".join(f"Alpha{i} beta gamma delta epsilon zeta eta theta." for i in range(30))
    chunks = chunk_text(text, max_words=30, overlap=6)
    tail = chunks[0].split()[-6:]
    assert " ".join(tail) in chunks[1]


def test_long_sentence_is_split_not_dropped():
    long = " ".join(f"w{i}" for i in range(300)) + "."
    chunks = chunk_text(long, max_words=100, overlap=10)
    assert len(chunks) >= 3 and "w299." in " ".join(chunks)


def test_chunk_invalid_overlap():
    import pytest
    with pytest.raises(ValueError):
        chunk_text("a b c", max_words=5, overlap=5)


# ── RRF ──────────────────────────────────────────────────────────────────────

def test_rrf_scores_and_order():
    fused = dict(rrf_fuse([[1, 2, 3], [3, 2, 1]], k=60))
    assert fused[2] == 2 / 62
    assert fused[1] == fused[3] == 1 / 61 + 1 / 63
    assert [d for d, _ in rrf_fuse([[1, 2], [1, 3]])][0] == 1


def test_rrf_doc_in_one_list_still_scored():
    assert dict(rrf_fuse([[7], [8]]))[7] == 1 / 61


def test_bm25_tokenize_drops_stopwords():
    assert bm25_tokenize("The right to erasure of data") == ["right", "erasure", "data"]


# ── index ────────────────────────────────────────────────────────────────────

def test_modes_return_relevant_top_hit(make_index, corpus):
    idx = make_index(corpus)
    for mode in ("dense", "bm25", "hybrid"):
        top = idx.retrieve("right to erasure of personal data", top_k=1, mode=mode)[0]
        assert "erasure" in top["text"], mode


def test_bm25_catches_rare_exact_token(make_index):
    texts = [f"filler document number {i} about generic topics" for i in range(30)] + ["the xylophonic reactor failed"]
    idx = make_index(texts)
    assert "xylophonic" in idx.retrieve("xylophonic", top_k=1, mode="bm25")[0]["text"]


def test_hit_exposes_ranks_and_meta(make_index, corpus):
    idx = make_index(corpus, [{"source": f"s{i}"} for i in range(len(corpus))])
    hit = idx.retrieve("Eiffel Tower Paris", top_k=1)[0]
    assert hit["source"] == "s3" and hit["dense_rank"] == 1 and hit["bm25_rank"] == 1


def test_rerank_replaces_scores(make_index, corpus):
    idx = make_index(corpus)
    hits = idx.retrieve("Eiffel Tower Paris", top_k=2, rerank=True)
    assert "fused_score" in hits[0] and hits[0]["score"] >= hits[1]["score"]


def test_where_filter(make_index, corpus):
    idx = make_index(corpus, [{"kind": "law" if i < 3 else "other"} for i in range(len(corpus))])
    hits = idx.retrieve("Eiffel Tower", top_k=5, where=lambda m: m["kind"] == "law")
    assert hits and all(h["kind"] == "law" for h in hits)
    assert idx.retrieve("anything", where=lambda m: False) == []


def test_empty_index_and_bad_mode(make_index):
    import pytest
    idx = make_index()
    assert idx.retrieve("x") == []
    idx.add(["some text here"])
    with pytest.raises(ValueError):
        idx.retrieve("x", mode="magic")


def test_remove_where_keeps_index_consistent(make_index, corpus):
    idx = make_index(corpus, [{"source": "a" if i < 3 else "b"} for i in range(len(corpus))])
    assert idx.remove_where(lambda m: m["source"] == "a") == 3
    assert len(idx) == 3
    assert "Eiffel" in idx.retrieve("Eiffel Tower", top_k=1)[0]["text"]
    assert idx.retrieve("erasure", top_k=3, mode="bm25") == [] or all(h["source"] == "b" for h in idx.retrieve("erasure", top_k=3))


def test_save_load_roundtrip(make_index, corpus, tmp_path, encoder):
    idx = make_index(corpus, [{"source": "x"}] * len(corpus))
    idx.save(tmp_path)
    loaded = HybridIndex.load(tmp_path, encoder=encoder)
    assert len(loaded) == len(idx)
    assert loaded.retrieve("Mount Everest", top_k=1)[0]["text"] == idx.retrieve("Mount Everest", top_k=1)[0]["text"]


def test_add_document_chunks_with_source(make_index):
    idx = make_index()
    n = idx.add_document("First sentence about cats. " * 30, source="doc.txt", max_words=40, overlap=5)
    assert n > 1 and all(m["source"] == "doc.txt" for m in idx.metas)
