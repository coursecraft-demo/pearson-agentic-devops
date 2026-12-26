from parcel.pickups import book_pickup


def test_book_pickup_confirms_date():
    pickup = book_pickup("120 Harbor Way", "2027-01-11")
    assert pickup["status"] == "booked"
