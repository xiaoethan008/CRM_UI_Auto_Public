import json
import os
import random
from dataclasses import dataclass
from pathlib import Path


CITY_DATA_FILE = Path(__file__).with_name("order_cities.json")


@dataclass(frozen=True)
class OrderCity:
    name_cn: str
    name_en: str
    search_terms: tuple[str, ...]
    option_fragments: tuple[str, ...]
    airport_keywords: tuple[str, ...] = ()

    @property
    def display_name(self) -> str:
        return f"{self.name_cn}/{self.name_en}"


def _load_order_cities() -> list[OrderCity]:
    raw_rows = json.loads(CITY_DATA_FILE.read_text(encoding="utf-8"))
    cities: list[OrderCity] = []

    for row in raw_rows:
        cities.append(
            OrderCity(
                name_cn=row["name_cn"],
                name_en=row["name_en"],
                search_terms=tuple(row.get("search_terms", [])) or (row["name_cn"], row["name_en"]),
                option_fragments=tuple(row.get("option_fragments", [])) or (row["name_cn"], row["name_en"]),
                airport_keywords=tuple(row.get("airport_keywords", [])),
            )
        )

    return cities


ORDER_CITIES = _load_order_cities()


def resolve_order_route_seed() -> int | None:
    raw_seed = os.getenv("ORDER_ROUTE_SEED", "").strip()
    if not raw_seed:
        return None
    try:
        return int(raw_seed)
    except ValueError:
        return None


def build_random_city_pairs(*, pair_count: int = 5, seed: int | None = None) -> list[tuple[OrderCity, OrderCity]]:
    rng = random.Random(resolve_order_route_seed() if seed is None else seed)
    route_pairs: list[tuple[OrderCity, OrderCity]] = []
    seen_pairs: set[tuple[str, str]] = set()

    while len(route_pairs) < pair_count:
        departure_city, destination_city = rng.sample(ORDER_CITIES, 2)
        pair_key = (departure_city.display_name, destination_city.display_name)
        if pair_key in seen_pairs:
            continue
        seen_pairs.add(pair_key)
        route_pairs.append((departure_city, destination_city))

    return route_pairs
