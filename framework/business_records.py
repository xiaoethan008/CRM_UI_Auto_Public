from dataclasses import dataclass


@dataclass(frozen=True)
class CustomerRecord:
    customer_name: str
    contact_name: str
    contact_tel: str
    contact_email: str
    customer_source: str
    matched_row: tuple[str, ...]


@dataclass(frozen=True)
class OrderRecord:
    customer: CustomerRecord
    order_number: str
    order_detail_url: str
    departure_city: str
    destination_city: str
    departure_search_terms: tuple[str, ...]
    destination_search_terms: tuple[str, ...]
    departure_option_fragments: tuple[str, ...]
    destination_option_fragments: tuple[str, ...]
    itinerary: dict[str, str]


@dataclass(frozen=True)
class QuotedOrderRecord:
    order: OrderRecord
    supplier_quote: str
    public_note: str
    internal_note: str
