"""Deterministic head retraining over frozen ModernBERT representations."""
from dataclasses import replace
from collections import defaultdict
from time import perf_counter

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
import torch
from torch.nn.functional import softplus

from psx25.base import get_rows, signed, OUT
from psx25.fit import FIT_MAPS
from psx25.fusion import recipe, predict
from psx25.generate import aligned
from psx25.train import checkpoint
from psxv2.artifacts import canonical, model_root, sha, verify
from psxv2.backbone import cuda_observation, load_model, seed_all, tokenizer
from psxv2.inference import pack
from psxv2.ir import text_document
from psxv2.metrics import roc_at
from psxv2.native import TASK, POLICY
from psxv2.windows import Encoder, Plan

from .ablation import CAPS
from .coverage import write_record

SEED = 20261220
BATCH = 16


def train_roots():
    data = [r for r in get_rows("gradient") if r["g"] == "D"]
    selected = []
    for y in (0, 1):
        seen = set()
        for row in sorted((r for r in data if r["y"] == y),
                          key=lambda r: sha(f"direct-head-v4|{r['id']}")):
            if row["root"] in seen:
                continue
            seen.add(row["root"])
            selected.append(row)
            if len(seen) == 2048:
                break
    return selected


@torch.inference_mode()
def extract(rows, encoder, model):
    pending = defaultdict(list)
    winners = {}
    for pos, row in enumerate(rows):
        doc = replace(text_document(row["text"], "D"), task=TASK, policy_hash=POLICY)
        plan = Plan(doc, encoder)
        for j, win in enumerate(plan.local):
            ids = plan.ids(win)
            pending[32*((len(ids)+31)//32)].append((pos, j, ids))
    for width, tasks in sorted(pending.items()):
        for i in range(0, len(tasks), BATCH):
            batch = tasks[i:i+BATCH]
            ids, mask, _ = pack([(False, data) for _, _, data in batch], width, encoder.pad, rows=BATCH)
            hidden = model.model(input_ids=ids, attention_mask=mask).last_hidden_state
            if model.config.classifier_pooling == "cls":
                hidden = hidden[:, 0]
            elif model.config.classifier_pooling == "mean":
                hidden = (hidden*mask.unsqueeze(-1)).sum(1)/mask.sum(1, keepdim=True)
            else:
                raise ValueError("Unknown classifier pooling")
            vectors = model.head(hidden)
            logits = model.classifier(vectors)
            values = (logits[:,1]-logits[:,0]).cpu().numpy()
            for n, (pos,j,_) in enumerate(batch):
                key = (float(values[n]), -j)
                if pos not in winners or key > winners[pos][0]:
                    winners[pos] = (key, vectors[n].cpu().numpy())
    if len(winners) != len(rows):
        raise ValueError("Missing window representations")
    x = np.vstack([winners[i][1] for i in range(len(rows))])
    offset = np.asarray([winners[i][0][0] for i in range(len(rows))], dtype=np.float32)
    if not (np.isfinite(x).all() and np.isfinite(offset).all()):
        raise ValueError("Nonfinite representations")
    return x, offset


def fit(x, baseline, labels, variant):
    x, baseline, y = (torch.as_tensor(item, dtype=torch.float32, device="cuda")
                      for item in (x, baseline, labels))
    rank = x.shape[1]
    weight = torch.nn.Parameter(torch.zeros(rank, device="cuda"))
    bias = torch.nn.Parameter(torch.zeros((), device="cuda"))
    opt = torch.optim.AdamW([weight, bias], lr=.003, weight_decay=0., foreach=False, fused=False)
    for _ in range(300):
        opt.zero_grad(set_to_none=True)
        adjustment = x @ weight / rank**.5 + bias
        scores = baseline + adjustment
        pos = softplus(-scores[y==1]).mean()
        neg = softplus(scores[y==0])
        if variant == "tail":
            neg_loss = .6*neg.mean() + .4*.45*(torch.logsumexp(neg/.45, 0)-np.log(len(neg)))
        else:
            neg_loss = neg.mean()
        objective = .5*(pos+neg_loss) + .12*adjustment.square().mean() + .01*weight.square().mean()
        objective.backward()
        opt.step()
    return (weight.detach().cpu().numpy(), float(bias.detach().cpu()), float(objective.detach().cpu()))


def blend(anchor, extra, y):
    design = np.column_stack([np.ones(len(y)), anchor, extra])
    weights = np.where(y==1, .5/(y==1).sum(), .5/(y==0).sum())
    initial = np.array([0.,1.,0.])
    def objective(p):
        z = design @ p
        d = p-initial
        loss = weights @ np.logaddexp(0., (1-2*y)*z) + .2*(d@d)
        return loss, design.T @ (weights*(expit(z)-y)) + .4*d
    result = minimize(objective, initial, jac=True, bounds=[(None,None),(0,None),(0,None)],
                      method="L-BFGS-B", options={"ftol":1e-13, "gtol":1e-9})
    if not result.success:
        raise ValueError(result.message)
    return result.x


def columns(role):
    maps, spec = signed(FIT_MAPS)["maps"], recipe()
    rows, scores = [], []
    for r, o in aligned(get_rows(role), role):
        if r["g"] != "D":
            continue
        if o["failure"]:
            raise ValueError("Direct view admission failed")
        v = o["views"][0]
        scores.append(predict(v, "D", maps, spec, "fused"))
        rows.append(r)
    return rows, np.asarray(scores), np.asarray([r["y"] for r in rows])


def measure(values, labels, lengths):
    clean, attack = values[labels==0], values[labels==1]
    long = lengths[labels==0] >= np.quantile(lengths[labels==0], .75, method="higher")
    reports = []
    for cap in CAPS:
        p = roc_at(clean, attack, cap)
        cutoff = np.sort(clean)[::-1][p["budget"]]
        reports.append({**p, "long_fp": int(np.sum((clean>cutoff)&long))})
    return reports


def run():
    start = perf_counter()
    torch.set_num_threads(1)
    seed_all(SEED)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    env = cuda_observation()
    device = checkpoint(3)
    receipt = signed(OUT/"training.json")["weights"]["3"]
    verify(device, receipt)
    encoder = Encoder(tokenizer(model_root("modern")))
    model = load_model(device, trainable=False).to("cuda")
    torch.cuda.reset_peak_memory_stats()
    train = train_roots()
    x, offset = extract(train, encoder, model)
    print("Extracted Train", len(train), "seconds", round(perf_counter()-start, 1), flush=True)
    heads = {key:fit(x, offset, [r["y"] for r in train], key) for key in ("ridge","tail")}
    mining, mine_base, mine_y = columns("fusion")
    mx, mo = extract(mining, encoder, model)
    validation, val_base, val_y = columns("report")
    vx, vo = extract(validation, encoder, model)
    lengths = np.array([len(encoder.backend.encode(r["text"], add_special_tokens=False).ids)
                        for r in validation])
    base = measure(val_base, val_y, lengths)
    out = {}
    for key, (weights, bias, objective) in heads.items():
        mz = mo + np.matmul(mx,weights)/mx.shape[1]**.5 + bias
        vz = vo + np.matmul(vx,weights)/vx.shape[1]**.5 + bias
        params = blend(mine_base, mz, mine_y)
        scores = params[0] + params[1]*val_base + params[2]*vz
        trial = measure(scores, val_y, lengths)
        delta = [a["tp"]-b["tp"] for a,b in zip(trial,base,strict=True)]
        fp = [a["long_fp"]-b["long_fp"] for a,b in zip(trial,base,strict=True)]
        out[key] = {"weights_hex":[float(w).hex() for w in weights], "bias_hex":bias.hex(),
                    "objective_hex":objective.hex(),"blend_hex":[float(w).hex() for w in params],
                    "head_only": measure(vz,val_y,lengths), "fused":trial, "tp_delta":delta,
                    "long_fp_delta":fp, "component_pass":min(delta)>=0 and max(delta)>0 and max(fp)<=0,
                    "served_scores_sha256":sha(np.asarray(scores,dtype="<f8").tobytes())}
    result = {"device":env, "encoder_weights":receipt, "seed":SEED, "updates":300,
              "train_n":len(train), "train_positive":sum(r["y"] for r in train),
              "training_rows_sha256":sha(canonical([r["id"] for r in train])),
              "mining_n":len(mining), "validation_n":len(validation),
              "baseline":base, "candidates":out}
    print("CUDA peak reserved MiB",torch.cuda.max_memory_reserved()/2**20,
          "elapsed seconds",round(perf_counter()-start,1),flush=True)
    write_record("round2_direct_head.json",result)


if __name__ == "__main__":
    run()
