from parcel.api import quote_response


def test_standard_quote():
    response = quote_response({"service": "standard", "weight_lb": "2"})
    assert response["total"] == "6.70"


def test_express_quote():
    response = quote_response({"service": "express", "weight_lb": "3"})
    assert response["total"] == "13.85"
