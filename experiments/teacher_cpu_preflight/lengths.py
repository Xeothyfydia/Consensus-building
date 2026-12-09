"""Run with tokenizers and jinja2. Argument: tokenizer asset directory (one folder per model)."""
import gzip
import json
import sys
from pathlib import Path
from jinja2 import Environment
from tokenizers import Tokenizer
from build import HERE, ROOT, rows

def measure(model, assets, records, student):
    directory=assets/model
    tokenizer=Tokenizer.from_file(str(directory/"tokenizer.json"))
    template=Environment(trim_blocks=True,lstrip_blocks=True).from_string((directory/"chat_template.jinja").read_text())
    lengths=[]
    for r in records:
        messages=r["messages"]
        rendered=template.render(messages=messages,add_generation_prompt=not student,enable_thinking=not student)
        ids=tokenizer.encode(rendered,add_special_tokens=False).ids
        if student:
            assert messages[-1]["role"]=="assistant" and messages[-1]["content"] in rendered
            assert rendered.rstrip().endswith(messages[-1]["content"]+"<|im_end|>")
        else:
            assert messages[-1]["content"] in rendered and rendered.endswith("<think>\n")
        lengths.append((len(ids),r["checkpoint_id"]))
    lengths.sort()
    return dict(revision=(directory/"revision").read_text(),count=len(lengths),median=lengths[len(lengths)//2][0],
                p95=lengths[int(.95*(len(lengths)-1))][0],maximum=lengths[-1],above_4096=sum(n>4096 for n,_ in lengths),
                above_8192=sum(n>8192 for n,_ in lengths))

if __name__=="__main__":
    assets=Path(sys.argv[1])
    result={"teacher_prompt":measure("Qwen3.5-27B-FP8",assets,map(json.loads,gzip.open(HERE/"inputs.jsonl.gz","rt")),False)}
    for split in ("train","validation"):
        result["original_student_pair_"+split]=measure("Qwen3.5-2B",assets,rows(ROOT/f"training_data/multi_checkpoint_teacher/{split}.jsonl"),True)
    (HERE/"lengths.json").write_text(json.dumps(result,indent=2)+"\n")
