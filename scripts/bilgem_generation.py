"""GSM8K'de MLX'in ürettiği metni görevdeki ilk durdurma dizisine kadar tut."""
from __future__ import annotations


def generate_until(lm, requests):
    """Tek GPU. MLXLM.generate_until ile aynı şablon, örnekleme ve metin kesimi.

    MLX-LM 0.32.2 durdurma metinlerini tüm üretimin sonunda arıyor. Her sekiz
    adımda çözülmüş metne de bakarak tamamlanmış yanıtları kuyruktan çıkar.
    Sayı ya da #### görmek tek başına üretimi durdurmaz.
    """
    import mlx.core as mx
    from mlx_lm.evaluate import _lstrip, _rstrip_until
    from mlx_lm.generate import BatchGenerator

    tok = lm.tokenizer
    prompts, options = zip(*(r.args for r in requests))
    tokens = [tok.encode(p, add_special_tokens=True) for p in prompts]
    caps = [opt["max_gen_toks"] for opt in options]
    gen = BatchGenerator(lm._model, stop_tokens=[[t] for t in tok.eos_token_ids],
                         sampler=lm._sampler, prefill_batch_size=lm._batch_size,
                         completion_batch_size=lm._batch_size)
    try:
        ids = gen.insert(tokens, caps)
        stops = {uid: opt["until"] for uid, opt in zip(ids, options, strict=True)}
        output = {uid: [] for uid in ids}
        finished = {}
        while responses := gen.next_generated():
            remove = []
            for r in responses:
                uid = r.uid
                if r.finish_reason != "stop":
                    output[uid].append(r.token)
                if r.finish_reason is None and len(output[uid]) % 8:
                    continue
                text = tok.decode(output[uid])
                result = _rstrip_until(text, stops[uid])
                if r.finish_reason is None:
                    if result == text:
                        continue
                    remove.append(uid)
                if tok.has_thinking:
                    result = _lstrip(result, tok.think_end)
                finished[uid] = result
            if remove:
                with mx.stream(gen.stream):
                    gen.remove(remove)
            if remove or any(r.finish_reason is not None for r in responses):
                print(f"GSM8K {len(finished)}/{len(ids)}", flush=True)
        print(f"Üretilen token sayısı {sum(map(len, output.values()))}", flush=True)
        return [finished[uid] for uid in ids]
    finally:
        gen.close()
