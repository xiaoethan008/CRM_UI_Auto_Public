import re

from framework.business_records import CustomerRecord


def phone_matches_masked(raw_phone: str, masked_phone: str) -> bool:
    normalized_raw = re.sub(r"\D", "", raw_phone)
    normalized_masked = masked_phone.replace(" ", "")
    if not normalized_raw or not normalized_masked:
        return False

    last_four = normalized_raw[-4:]
    country_code_match = normalized_masked.startswith("+86") or normalized_masked.startswith("86")
    local_match = normalized_masked.endswith(last_four)
    return country_code_match or local_match


def email_matches_masked(raw_email: str, masked_email: str) -> bool:
    normalized_raw = raw_email.strip().lower()
    normalized_masked = masked_email.strip().lower()
    if not normalized_raw or not normalized_masked or "@" not in normalized_raw:
        return False

    local_part, domain = normalized_raw.split("@", 1)
    local_prefix = local_part[:2]
    domain_suffix = domain[-2:]
    return local_prefix in normalized_masked and domain_suffix in normalized_masked


def assert_order_page_customer_backfill(
    *,
    order_page,
    customer_record: CustomerRecord,
    selected_contact_text: str,
    expected_customer_type: str = "个人直客",
) -> None:
    assert customer_record.contact_name in selected_contact_text
    assert order_page.customer_name_value() == customer_record.customer_name
    assert order_page.customer_type_value() == expected_customer_type
    assert order_page.customer_source_value() == customer_record.customer_source
    assert phone_matches_masked(customer_record.contact_tel, order_page.contact_tel_value())
    assert email_matches_masked(customer_record.contact_email, order_page.contact_email_value())
