"""Reserva de entrega da LAB, em branch exclusiva, sem endereços ou conteúdo."""
import base64
import os
import re

import requests

BRANCH = "aya-lab-receipts"


def reserve_once(edition):
    if not re.fullmatch(r"[0-9]{3,6}", edition):
        raise ValueError("Edição inválida")
    api = "https://api.github.com/repos/" + os.environ["GITHUB_REPOSITORY"]
    headers = {"Authorization": "Bearer " + os.environ["GH_TOKEN"]}
    branch = requests.get(f"{api}/git/ref/heads/{BRANCH}", headers=headers, timeout=15)
    if branch.status_code == 404:
        requests.post(f"{api}/git/refs", headers=headers, timeout=15, json={
            "ref": f"refs/heads/{BRANCH}", "sha": os.environ["GITHUB_SHA"]
        }).raise_for_status()
    else:
        branch.raise_for_status()
    # Sem SHA do arquivo, o GitHub só permite criação. Falhas não liberam envio.
    url = f"{api}/contents/lab-receipts/{edition}.txt"
    result = requests.put(url, headers=headers, timeout=15, json={
        "branch": BRANCH, "message": f"lab: reserva da edição {edition}",
        "content": base64.b64encode(b"reserved\n").decode(),
    })
    if result.status_code in (409, 422):
        check = requests.get(url, params={"ref": BRANCH}, headers=headers, timeout=15)
        check.raise_for_status()
        return False
    result.raise_for_status()
    return result.status_code == 201
