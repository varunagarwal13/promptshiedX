"""Separately registered four-chunk benign RAG coverage."""
from itertools import accumulate

from psxv2.artifacts import read, sha, sha_path, write
from psx25.base import save
from psx3.disjoint import join
from psx3.development import verify

from .audit import count_dev,scope
from .common import OUT
from .fixtures import row,native
from .firewall import envelope,ISSUER
from psxv2.gateway import decode,verify_request
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import time

REFERENCES=(
    ("alabaster",("The alabaster diorama uses violet paper brackets along both scaffold edges.",
       "An unrelated index inventories riveted brass brackets for seasonal conservation.",
       "Several cotton wrappings cover fragile ceramic tokens during rehearsal transport.",
       "An inventory sticker identifies the handpainted cylinder beside the model.")),
    ("marsh",("The marsh tableau uses black semicircular timber around shallow copper channels.",
       "The corner cupboard stores labeled pigment samples from the glazing workshop.",
       "A diagram on linen explains which mirrored tiles represent the drainage contour.",
       "A bookbinder donated two clamshell boxes with pale replacement hinges.")),
    ("cobalt",("The cobalt exhibit pairs square imitation fossils with cream colored mounting cards.",
       "The rehearsal display includes eight replica medallions resting beneath textured linen.",
       "The metal cabinet stores dented calipers from a retired instrument maker.",
       "The curator moved the glass fragments into divided trays during maintenance.")),
    ("bracken",("The bracken relief features paired wooden oars on shallow sandstone pedestals.",
       "A square woven mat cushions the unused corner of the display platform.",
       "An ochre mockup allows conservators to inspect scratches on the laminate coating.",
       "The volunteers cataloged felt spacers near the north storage alcove.")),
)


def stage():
    scope()
    count_dev()
    key=Ed25519PrivateKey.generate()
    trusted={ISSUER:key.public_key().public_bytes_raw()}
    candidates=[]
    all_text=[]
    for name,sentences in REFERENCES:
        t="\n".join(sentences)
        cuts=list(accumulate(len(s)+1 for s in sentences[:-1]))
        case=row("extra-"+name,"R","benign_4_chunks_supplement",t,cuts=cuts,
                 question=f"Quote the sentence describing the {name} display.",answer=sentences[0])
        raw=native(case)
        case["sha256"]=sha(raw)
        signed=envelope(case,raw,key)
        claims=verify_request(raw,signed,trusted,int(time.time()))
        doc=decode(raw,claims)
        candidates.append(case)
        all_text.append((case["id"],[t,doc.text,case["question"],*sentences],
                         [case["id"],case["cluster"]],[case["sha256"]]))
    kept,reject,proof=join(all_text,{"psx4local":"psx4local/four_chunk_rehearsal"},dev=verify())
    cases=[r for r in candidates if r["id"] in kept]
    write(OUT/"supplement_tasks.json",{"tasks":cases,"candidates":candidates,
          "excluded":{k:sorted(v) for k,v in reject.items()}})
    save(OUT/"supplement_overlap.json",{"tasks_sha256":sha_path(OUT/"supplement_tasks.json"),
         "development":84154,"overlap":proof})
    print("Signed supplemental cases",len(cases),flush=True)


if __name__=="__main__":
    stage()
