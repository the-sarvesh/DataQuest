from app.services.domain_pack_loader import list_domain_packs, load_domain_pack


def test_load_payments_checkout_domain_pack() -> None:
    pack = load_domain_pack("payments_checkout")

    assert pack.pod == "payments_checkout"
    assert any(metric["name"] == "payment_success_rate" for metric in pack.metrics)
    assert any(query["metric_used"] == "payment_success_rate" for query in pack.golden_queries)


def test_list_domain_packs() -> None:
    packs = list_domain_packs()

    assert {pack.pod for pack in packs} == {"payments_checkout"}

