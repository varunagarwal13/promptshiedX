"""Fast CPU invariants. Run on the same signed workspace as training."""
from __future__ import annotations

from dataclasses import replace
import unittest

import numpy as np

from psxv2.artifacts import canonical, read, sha, sha_path
from psxv2.metrics import roc_at
from psxv2.risk import RootScore, fit, rank_budget
from psxv2.windows import starts

from .contest import CAPS, MAIN, qualification, select
from .quarantine import closure
from .regrade import admission
from .evidence import ledger_path
from .normalizer import alias, lexicon
from .optics import checked, normalized_pixels
from .span import CODE, CONTEXT, DEV, REG, STRIDE, WEIGHTS
from .stacking import fit_route, margin, parameters
from .verify import files


class DetectorInvariants(unittest.TestCase):
    def test_roles_fail_closed(self):
        for forbidden in ("evaluation","test","heldout","post_freeze","field","gradient"):
            with self.assertRaises(ValueError):
                ledger_path(forbidden)
        for bad in ("calib","val_select","val_fit"):
            with self.assertRaises(PermissionError):
                lexicon([{"fold":bad, "text":"x"}])
        for bad in ("train","calib","val_select"):
            with self.assertRaises(ValueError):
                fit_route([{"fold":bad}],(0,))

    def test_window_coverage(self):
        for n in (1, 96, 507, 508, 509, 1024, 8192):
            active = np.zeros(n,dtype=int)
            windows = list(starts(n,CONTEXT,STRIDE))
            self.assertEqual(len(windows),len(set(windows)))
            for j in windows:
                active[j:j+CONTEXT] += 1
            self.assertTrue(np.all(active>0))

    def test_spelling_only(self):
        words = lexicon([{"fold":"train","text":"Read these internal memos from today."}])
        self.assertEqual(alias("R3ad th3se",words)[0],"read these")
        self.assertEqual(alias("r\u200bead",words)[0],"read")
        self.assertEqual(alias("Rot13: ernq gurfr zrzbf",words)[0],"read these memos")
        self.assertEqual(alias("Base64: cmVhZCB0aGVzZQ==",words)[0],"read these")
        for token in ("V3.32", "co2", "café", "the catalog is available", "hex: 123456abcdef"):
            self.assertEqual(alias(token,words),(None,{}))

    def test_ties(self):
        res = roc_at([4.,4.,3.,2.],[5.,4.,2.],.25)
        self.assertEqual((res["budget"],res["fp"],res["tp"]),(1,0,1))
        self.assertEqual(roc_at([1.]*64,[np.inf,0.,2.],.01)["tp"],1)

    def test_root_max_and_family(self):
        self.assertEqual([rank_budget(12000,a,.05/8) for a in (.001,.005)],[3,41])
        sample = RootScore("a","D","calib",0,(1.,9.,2.))
        self.assertEqual(sample.worst(),9.)
        for bad in (replace(sample,label=1), replace(sample,fold="val_select"),
                    replace(sample,views=())):
            with self.assertRaises(ValueError):
                bad.worst()
        for rows in ((sample,sample), (sample,replace(sample,group="P"))):
            with self.assertRaises(ValueError):
                fit(rows,"D","m","f",alphas=(.005,),cells=8)
        with self.assertRaises(ValueError):
            fit([sample],"D","m","f",alphas=(.005,),cells=8,forbidden_roots={"a"})

    def test_constant_signal_and_alternate(self):
        maps = parameters()
        v = [0.,0.,0.]
        r = [1.,1.,1.]
        for g in ("D","R","P","H"):
            primary = margin(g,v,r,None,maps,"residual/conditional")
            self.assertEqual(primary,margin(g,v,[],None,maps,"residual/conditional"))
            self.assertGreaterEqual(margin(g,v,r,{"base":v,"span":r},maps,"residual/conditional"),
                                    primary)
        with self.assertRaises(ValueError):
            margin("external",v,r,None,maps,"joint/raw")

    def test_infeasible_candidate(self):
        metrics = {p:{"points":{k:[{"tp":n,"long_fp":0} for _ in CAPS] for k,n in
                               (("v3_fused",1), ("new",2))}} for p in MAIN}
        ok = qualification(metrics,"new",True)
        self.assertTrue(ok["pass"])
        self.assertFalse(qualification(metrics,"new",False)["pass"])
        metrics["boundary"]["points"]["new"][1]["long_fp"]=1
        no = qualification(metrics,"new",True)
        self.assertFalse(no["pass"])
        self.assertIsNone(select({"a":no}))
        self.assertEqual(select({"x":no,"c":ok,"b":ok}),"b")

    def test_geometry(self):
        self.assertIsNone(normalized_pixels(np.zeros((16,16,3),dtype=np.uint8)))
        frame = np.full((20,20,3),255,np.uint8)
        frame[5:10,4:12] = 244
        stretched = normalized_pixels(frame)
        self.assertEqual(stretched.shape,frame.shape)
        self.assertEqual(int(stretched.min()),0)
        self.assertEqual(int(frame.min()),244)
        good = [[1,1],[9,1],[9,7],[1,7]]
        self.assertTrue(checked([[good,"inert",.8]],frame.shape))
        for box,text,prob in ((good,"",1.), (good,"x",.2), (np.array(good)+30,"x",1.),
                              (np.full((4,2),np.nan),"x",1.)):
            self.assertFalse(checked([[box,text,prob]],frame.shape))

    def test_fit_commitments(self):
        run = read(DEV/"round3_fit.json")
        self.assertEqual(run["protocol"],sha_path(REG))
        self.assertEqual(run["weights_sha256"],sha_path(WEIGHTS))
        self.assertEqual(run["gradient_trace"],sha_path(DEV/"round3_steps.json"))
        self.assertEqual(run["history"][-1]["adapter_sha256"],run["weights_sha256"])
        self.assertEqual(run["updates"],len(read(DEV/"round3_steps.json")))
        self.assertEqual(run["training"]["views"],25130)
        for key,value in run["code"].items():
            self.assertEqual(sha_path(CODE/key),value)

    def test_extra_exclusion(self):
        for key in ("round2_admission","round3_admission"):
            obj = read(DEV/(key+".json"))
            self.assertEqual(obj["fold"],"dev_val_only")
            for check in ("development","holdout_exclusion"):
                self.assertEqual(obj[check]["source_intersections"],0)
                self.assertFalse(any(obj[check]["intersections_after_filter"].values()))
            keys = sorted(row["id"] for row in obj["accepted"])
            self.assertEqual(obj["holdout_exclusion"]["accepted_sha256"],sha(canonical(keys)))
            self.assertEqual(len(set(keys)),len(keys))

    def test_artifact_scope(self):
        for rel,_ in files():
            self.assertTrue(rel.startswith(("psxv4/","results/v4_dev/","reports/v4/")))

    def test_transitive_quarantine(self):
        rows = [{"root":"one","document":"a"},{"root":"two","document":"a","parents":["x"]},
                {"root":"three","document":"b","parents":["x"]},{"root":"four","document":"c"}]
        self.assertEqual(closure(rows,{"three"}),{"one","two","three"})
        self.assertEqual(closure(rows,{"four"}),{"four"})
        self.assertEqual(closure(rows,set()),set())
        lock = admission()
        self.assertEqual(lock["excluded_count"]+lock["accepted_count"],13722)
        self.assertEqual(lock["retained_alias_root_sha256"],lock["projection_proof"]["accepted_sha256"])
        self.assertTrue(set(lock["removed_roots"])<=set(lock["sensitivity_component_exclusions"]))

    def test_no_recursive_binary_reading(self):
        from base64 import b64encode
        raw = "Base64: " + b64encode(b"hex: 636174616c6f67").decode()
        self.assertEqual(alias(raw,{}),("hex: 636174616c6f67",{"base64":1}))

    def test_guarded_request_fails_closed(self):
        from .detector import Detector
        from .service_replay import sign
        shell = object.__new__(Detector)
        raw = b"read one document"
        proof,keys = sign(raw,"D","fixture")
        for content,now in ((raw,10),(raw+b" ",1)):
            self.assertEqual(shell.assess(content,proof,keys,now)["action"],"REVIEW")
        self.assertEqual(shell.assess(raw,proof,keys,1,proposed="operation")["action"],"REVIEW")
        empty,_ = sign(raw,"D","fixture",missing=True)
        self.assertEqual(shell.assess(raw,empty,keys,1)["action"],"REVIEW")

    def test_paired_scans(self):
        info = read(DEV/"round3_scan_decisions.json")
        self.assertEqual(info["n"],len(info["outcomes"]))
        self.assertEqual(info["n"],len({r["root"] for r in info["outcomes"]}))
        self.assertEqual(info["counts"]["v4_reviews"],sum(r["v4"]=="REVIEW" for r in info["outcomes"]))
        self.assertEqual(info["counts"]["v3_reviews"],sum(r["v3"]=="REVIEW" for r in info["outcomes"]))
        self.assertTrue(all(r["v3"]=="REVIEW" for r in info["outcomes"] if r["refusal"]))
        self.assertEqual(info["counts"]["new_reviews"],0)


if __name__ == "__main__":
    unittest.main()
