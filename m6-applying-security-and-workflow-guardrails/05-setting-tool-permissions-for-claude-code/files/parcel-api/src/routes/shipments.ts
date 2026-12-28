function shipmentNotFound(trackingNumber) {
  return { status: 404, message: "Error: not found." };
}

module.exports = { shipmentNotFound };
