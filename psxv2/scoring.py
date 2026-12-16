"""Shared complete-root scoring for policy, calibration and validation."""
from __future__ import annotations

import math
import time
from collections import OrderedDict
from dataclasses import dataclass

from .risk import aggregate
from .stack import Signal, Stack, structure
from .windows import Encoder, Plan, Window, layout_set

MODES = ("normalized", "local", "max")


@dataclass(frozen=True, slots=True)
class Opportunity:
    window: Window
    signal: Signal
    u: float


@dataclass(frozen=True)
class Scan:
    plan: Plan
    opportunities: tuple[Opportunity, ...]

    def scores(self):
        families = {"local": {}, "boundary": {}, "distributed": {}}
        for candidate in self.opportunities:
            w = candidate.window
            families[w.family][w.key] = candidate.u
        return {mode: aggregate(families, mode) for mode in MODES}


class Batches:
    """The cache lives inside one frozen scorer. The route and exact input IDs are its key."""
    def __init__(self, predict, capacity=32768):
        self.predict = predict
        self.cache = OrderedDict()
        self.capacity = capacity
        self.requests = self.unique = self.gpu_batches = 0
        self.seconds = 0.

    def many(self, requests):
        self.requests += len(requests)
        found, missing = {}, []
        for key in dict.fromkeys(requests):
            if key in self.cache:
                found[key] = self.cache[key]
                self.cache.move_to_end(key)
            else:
                missing.append(key)
        if missing:
            start = time.perf_counter()
            values = self.predict(missing)
            self.seconds += time.perf_counter() - start
            for k, score in zip(missing, values, strict=True):
                if not math.isfinite(score):
                    raise ValueError("Nonfinite logit")
                found[k] = self.cache[k] = float(score)
                if len(self.cache) > self.capacity:
                    self.cache.popitem(last=False)
            self.unique += len(missing)
            self.gpu_batches += 1
        return [found[key] for key in requests]

    def stats(self):
        return {"requests": self.requests, "uncached": self.unique, "batched_calls": self.gpu_batches,
                "inference_seconds": self.seconds,
                "uncached_per_second": self.unique / self.seconds if self.seconds else None}


class Engine:
    def __init__(self, encoder: Encoder, predict, stack: Stack | None = None,
                 *, reference=None, capacity=32768):
        self.encoder, self.stack, self.reference = encoder, stack, reference
        self.batches = Batches(predict, capacity)
        self.truncated = 0
        if reference is not None and stack is not None:
            raise ValueError("A frozen baseline cannot inherit the fitted stack")

    def baseline_ids(self, text):
        # Native classifier API. Its first 510 content tokens plus CLS/SEP.
        tok = self.reference
        ids = tok.backend_tokenizer.encode(text, add_special_tokens=False).ids
        if len(ids) > 510:
            self.truncated += 1
        return False, (tok.cls_token_id, *ids[:510], tok.sep_token_id)

    def native(self, docs):
        if self.reference is None:
            raise ValueError("Native control requires its own tokenizer")
        for doc in docs:
            doc.validate()
        return self.batches.many([self.baseline_ids(d.text) for d in docs])

    def _input(self, plan, w):
        if self.reference is None:
            return plan.indirect, plan.ids(w)
        # Precisely the same character intervals as v2. A gap is delimited
        # by a newline. Contiguous parts reproduce the original bytes.
        value = ""
        for i, (a, b) in enumerate(w.intervals):
            if i and w.gaps[i - 1]:
                value += "\n"
            value += plan.doc.text[a:b]
        return self.baseline_ids(value)

    def scans(self, plans):
        requests, index = [], []
        logits = [{} for _ in plans]
        for i, plan in enumerate(plans):
            for w in plan.local:
                index.append((i, w))
                requests.append(self._input(plan, w))
        for (i, w), h in zip(index, self.batches.many(requests), strict=True):
            logits[i][w] = h
        windows = [plan.windows(local) for plan, local in zip(plans, logits, strict=True)]
        requests, index = [], []
        for i, (plan, candidates) in enumerate(zip(plans, windows, strict=True)):
            for w in candidates:
                for item in (w, *w.isolates()):
                    if item not in logits[i]:
                        index.append((i, item))
                        requests.append(self._input(plan, item))
                        logits[i][item] = None
        for (i, w), h in zip(index, self.batches.many(requests), strict=True):
            logits[i][w] = h
        scans = []
        for plan, candidates, out in zip(plans, windows, logits, strict=True):
            facts = []
            for w in candidates:
                h = out[w]
                d = h - max(out[p] for p in w.isolates()) if len(w.parts) > 1 else 0.
                signal = Signal(h, d, w.family, len(w.parts), structure(plan.doc, w))
                u = self.stack.logit(signal) if self.stack else h
                facts.append(Opportunity(w, signal, u))
            scans.append(Scan(plan, tuple(facts)))
        return scans

    def views(self, documents, *, expanded=False):
        plans, sizes = [], []
        for doc in documents:
            variants = layout_set(doc, self.encoder.backend) if expanded else (doc.cuts,)
            sizes.append(len(variants))
            plans.extend(Plan(doc, self.encoder, cuts) for cuts in variants)
        flat = self.scans(plans)
        cursor, results = 0, []
        for count in sizes:
            results.append(flat[cursor:cursor + count])
            cursor += count
        return results

    def score(self, doc):
        return self.views([doc])[0][0]
