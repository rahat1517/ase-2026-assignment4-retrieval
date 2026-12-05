import re
import unicodedata

BN_TO_ASCII = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
WORD = re.compile(r"[\w\u0980-\u09FF]+")
HEADING = re.compile(r"^[0-9০-৯]+\.\s+\S", re.MULTILINE)

BN_SUFFIXES = sorted([unicodedata.normalize("NFC", x) for x in ["গুলো", "গুলি", "গুলোর", "দের", "রা", "ের", "য়ের", "কে", "তে", "য়", "র", "এ", "টি", "টা"]],
                     key=len, reverse=True)


def tok_split(text):
    return text.lower().split()


def tok_words(text):
    return WORD.findall(unicodedata.normalize("NFC", text.lower()).translate(BN_TO_ASCII))


def tok_stem(text):
    out = []
    for w in tok_words(text):
        for s in BN_SUFFIXES:
            if w.endswith(s) and len(w) - len(s) >= 2:
                w = w[: -len(s)]
                break
        out.append(w)
    return out


def tok_ngrams(text, n=3):
    out = []
    for w in tok_words(text):
        out.append(w)
        padded = f"#{w}#"
        out.extend(padded[i:i + n] for i in range(len(padded) - n + 1))
    return out


TOKENIZERS = {"split": tok_split, "words": tok_words, "stem": tok_stem, "ngrams": tok_ngrams}


def chunk_whole(notice, size):
    return [notice["text"]]


def chunk_heading(notice, size):
    text = notice["text"]
    starts = [m.start() for m in HEADING.finditer(text)] or [0]
    if starts[0] != 0:
        starts.insert(0, 0)
    bounds = starts + [len(text)]
    return [text[a:b].strip() for a, b in zip(bounds, bounds[1:]) if text[a:b].strip()]


def chunk_fixed(notice, size):
    words = notice["text"].split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size)] or [""]


CHUNKERS = {"whole": chunk_whole, "heading": chunk_heading, "fixed": chunk_fixed}


def make_chunks(notices, cfg):
    chunker = CHUNKERS[cfg["chunker"]]
    chunks = []
    for n in notices:
        for i, body in enumerate(chunker(n, cfg.get("chunk_size", 80))):
            text = f"{n['title']} ({n['published']})\n{body}" if cfg.get("add_title") else body
            chunks.append({"doc_id": n["doc_id"], "chunk": i, "text": text, "notice": n})
    return chunks
