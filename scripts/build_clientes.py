
import csv
import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "clientes.csv"
OUT_PATH = ROOT / "clientes.json"

FIELDS = [
    "nombre",
    "rubro",
    "logo",
    "resena_google",
    "como_llegar",
    "instagram",
    "whatsapp",
    "tiktok",
    "sitio_web",
    "mercado_pago",
    "titular",
    "cuit",
    "cvu",
    "alias",
    "bancos",
]

URL_FIELDS = {
    "resena_google",
    "como_llegar",
    "instagram",
    "whatsapp",
    "tiktok",
    "sitio_web",
    "mercado_pago",
}


def valid_url(val: str) -> bool:
    p = urlparse(val)
    return p.scheme in ("http", "https") and bool(p.netloc)


def main() -> None:
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"No existe {CSV_PATH}")

    data = {}
    seen = set()

    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):
            slug = (row.get("slug") or "").strip()
            if not slug:
                raise ValueError(f"Fila {i}: falta slug")
            if slug in seen:
                raise ValueError(f"Fila {i}: slug duplicado '{slug}'")
            seen.add(slug)

            entry = {k: (row.get(k) or "").strip() for k in FIELDS}

            if entry["logo"]:
                rel = entry["logo"].lstrip("./")
                logo_path = (ROOT / rel).resolve()
                if not logo_path.exists():
                    raise FileNotFoundError(f"Fila {i} ({slug}): no existe logo {entry['logo']}")

            for field in URL_FIELDS:
                val = entry[field]
                if val and not valid_url(val):
                    raise ValueError(f"Fila {i} ({slug}): URL inválida en {field} -> {val}")

            for b in [x.strip().lower() for x in entry["bancos"].split("|") if x.strip()]:
                banco_path = (ROOT / "bancos" / f"{b}.png").resolve()
                if not banco_path.exists():
                    raise FileNotFoundError(f"Fila {i} ({slug}): no existe bancos/{b}.png")

            data[slug] = entry

    OUT_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"OK: {len(data)} clientes escritos en {OUT_PATH.name}")


if __name__ == "__main__":
    main()