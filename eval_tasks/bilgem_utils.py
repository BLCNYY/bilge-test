"""BİLGEM görevlerinin Türkçe alanları ve GSM8K tam sayı puanlaması."""

import re


def load_pinned_json(repo_id, revision, data_files, field=None, **metadata):
    from datasets import config, load_dataset
    from huggingface_hub import hf_hub_download

    # datasets çevrimdışıyken en son kullanılan sürüme dönebilir. Dosyayı SHA ile aç.
    files = {
        split: hf_hub_download(
            repo_id, filename, repo_type="dataset", revision=revision,
            local_files_only=config.HF_HUB_OFFLINE,
        )
        for split, filename in data_files.items()
    }
    return load_dataset("json", data_files=files, field=field)


def arc_documents(dataset):
    return dataset.select_columns(
        ["id", "question translated", "choices translated", "answerKey"]
    ).rename_columns({"question translated": "question", "choices translated": "choices"})


def gsm8k_prompt(doc):
    return (
        "Son satıra #### ve sayısal sonucu yaz.\n\n"
        f"Soru: {doc['question translated']}\nCevap:"
    )


def gsm8k_question(doc):
    return f"Soru: {doc['question translated']}\nCevap:"


def gsm8k_solution(doc):
    return doc["answer translated"].strip()


def _integer(text):
    text = text.replace("−", "-")
    if re.fullmatch(r"[+-]?[0-9]+", text):
        return int(text)

    # Bütün altın yanıtlar tam sayı. 1.234 ve 1,234 binlik gösterimidir.
    for thousands, decimal in ((".", ","), (",", ".")):
        grouped = rf"[+-]?[1-9][0-9]{{0,2}}(?:{re.escape(thousands)}[0-9]{{3}})+"
        if re.fullmatch(grouped + rf"(?:{re.escape(decimal)}0+)?", text):
            return int(text.partition(decimal)[0].replace(thousands, ""))

    integer_decimal = re.fullmatch(r"([+-]?[0-9]+)[.,]0+", text)
    return int(integer_decimal[1]) if integer_decimal else None


def gsm8k_exact_match(doc, results):
    gold = int(doc["gold_answer"].replace(",", ""))
    return {"exact_match": int(_integer(results[0]) == gold)}
