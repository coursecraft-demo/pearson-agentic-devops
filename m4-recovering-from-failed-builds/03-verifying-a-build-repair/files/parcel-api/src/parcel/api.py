from parcel.rates import quote


def quote_response(request):
    total = quote(request["service"], request["weight_lb"])
    return {"service": request["service"], "total": str(total)}
