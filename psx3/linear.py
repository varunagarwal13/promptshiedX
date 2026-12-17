"""Data-only reader for one pinned joblib checkpoint. Never unpickle or import Hub code."""
from __future__ import annotations

from io import BytesIO
import math
import pickletools
from sklearn.feature_extraction.text import TfidfVectorizer

import numpy as np
from scipy.special import expit

from psxv2.artifacts import read, sha
from .fetch import STORE, require

DIR = STORE / "models" / "linear"
CHECKSUM = "7b03101f2bc710fddcd41ee601754efae1a0b8bdb2b49a2f3e5f89f9a062cab1"
TYPES = {"sklearn.pipeline.Pipeline", "sklearn.feature_extraction.text.TfidfVectorizer",
         "sklearn.feature_extraction.text.TfidfTransformer",
         "sklearn.linear_model._logistic.LogisticRegression",
         "joblib.numpy_pickle.NumpyArrayWrapper"}


def array(src, value):
    dtype = value["dtype"]["code"]
    require(dtype in {"i4", "i8", "f8", "f4"} and value["subclass"] == "numpy.ndarray"
            and value["order"] in ("C", "F"), "Expected numeric array")
    shape = value["shape"]
    require(1 <= len(shape) <= 2 and all(type(n) is int and 0 < n <= 500000 for n in shape)
            and math.prod(shape) <= 500000, "Unexpected dimensions")
    if value.get("numpy_array_alignment_bytes"):
        length = int.from_bytes(src.read(1))
        require(length <= 64 and src.read(length) == b"\xff"*length, "Padding")
    dt = np.dtype("<"+dtype)
    return np.frombuffer(src.read(math.prod(shape)*dt.itemsize), dtype=dt).reshape(
        shape, order=value["order"])


def extract():
    data = (DIR/"tfidf_lr.joblib").read_bytes()
    require(sha(data) == CHECKSUM, "Unrecognized estimator")
    src, st, memo, mark = BytesIO(data), [], [], object()

    def marked():
        k = len(st)-1
        while k >= 0 and st[k] is not mark:
            k -= 1
        require(k >= 0, "Missing mark")
        result = st[k+1:]
        del st[k:]
        return result

    for opcode, arg, pos in pickletools.genops(src):
        op = opcode.name
        if op in ("PROTO", "FRAME"):
            continue
        if op == "STOP":
            require(src.tell() == len(data) and len(st) == 1, "Trailing instructions")
            return st[0]
        if op == "MEMOIZE":
            memo.append(st[-1])
        elif op in ("BINGET", "LONG_BINGET"):
            st.append(memo[arg])
        elif op in ("SHORT_BINUNICODE", "BINUNICODE", "BININT1", "BININT", "BINFLOAT",
                    "BININT2", "LONG1", "SHORT_BINBYTES"):
            st.append(arg)
        elif op == "MARK":
            st.append(mark)
        elif op in ("NONE", "NEWTRUE", "NEWFALSE", "EMPTY_DICT", "EMPTY_TUPLE", "EMPTY_LIST"):
            st.append({"NONE": None, "NEWTRUE": True, "NEWFALSE": False, "EMPTY_DICT": {},
                       "EMPTY_TUPLE": (), "EMPTY_LIST": []}[op])
        elif op == "SETITEM":
            v, k = st.pop(), st.pop()
            st[-1][k] = v
        elif op == "SETITEMS":
            vals = marked()
            st[-1].update(zip(vals[::2], vals[1::2], strict=True))
        elif op == "APPEND":
            v = st.pop()
            st[-1].append(v)
        elif op == "APPENDS":
            vals = marked()
            st[-1].extend(vals)
        elif op == "TUPLE":
            st.append(tuple(marked()))
        elif op in ("TUPLE1", "TUPLE2", "TUPLE3"):
            n = int(op[-1])
            st[-n:] = [tuple(st[-n:])]
        elif op == "STACK_GLOBAL":
            name, module = st.pop(), st.pop()
            st.append(module+"."+name)  # A plain string, never a Python callable.
        elif op == "NEWOBJ":
            args, name = st.pop(), st.pop()
            require(name in TYPES and args == (), "Unknown estimator type " + str(name))
            st.append({"kind": name})
        elif op == "REDUCE":
            args, fn = st.pop(), st.pop()
            require(fn == "numpy.dtype", "Unsupported numeric tag "+str(fn))
            st.append({"kind": fn, "code": args[0]})
        elif op == "BUILD":
            state = st.pop()
            if st[-1]["kind"] == "numpy.dtype":
                require(state[1] in ("<", "="), "Numeric endianness")
                continue
            st[-1].update(state)
            if st[-1]["kind"] == "joblib.numpy_pickle.NumpyArrayWrapper":
                st[-1] = array(src, st[-1])
        else:
            raise ValueError(f"Unsupported record tag {op} at {pos}")
    raise ValueError("Incomplete checkpoint")


class Linear:
    def __init__(self):
        pipe = extract()
        (name, v), (other, m) = pipe["steps"]
        require((name, other) == ("tfidf", "clf") and m["classes_"].tolist() == [0, 1]
                and m["kind"] == "sklearn.linear_model._logistic.LogisticRegression"
                and v["kind"] == "sklearn.feature_extraction.text.TfidfVectorizer",
                "Unexpected linear pipeline")
        options = {k: v[k] for k in ("lowercase", "strip_accents", "tokenizer", "preprocessor",
                                     "analyzer", "token_pattern", "ngram_range", "stop_words",
                                     "binary", "norm", "use_idf", "smooth_idf", "sublinear_tf")}
        require(v["dtype"] == "numpy.float64" and options["analyzer"] == "word"
                and options["tokenizer"] is None and options["preprocessor"] is None,
                "Unexpected external preprocessing")
        self.vector = TfidfVectorizer(vocabulary=v["vocabulary_"], **options)
        self.vector.idf_ = v["_tfidf"]["idf_"]
        self.coef = m["coef_"][0]
        self.bias = float(m["intercept_"][0])
        n = len(v["vocabulary_"])
        require(len(self.coef) == n == len(self.vector.idf_) and
                set(v["vocabulary_"].values()) == set(range(n))
                and np.isfinite(self.coef).all() and np.isfinite(self.vector.idf_).all(),
                "Missing classifier parameters")
        self.threshold, = (r["threshold"] for r in read(DIR/"metrics.json")["models"]
                           if r["name"] == "tfidf_lr")
        require(self.threshold == 0.4798498588104212, "External cutoff changed")

    def predict(self, docs):
        return expit(self.vector.transform(docs) @ self.coef + self.bias)
