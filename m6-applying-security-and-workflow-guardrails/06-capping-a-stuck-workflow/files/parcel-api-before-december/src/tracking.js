const shipments = new Map([["PX-1001", { status: "in transit" }]]);

export function trackingStatus(id) {
  const shipment = shipments.get(id);
  if (!shipment) throw new Error("Not found");
  return shipment.status;
}
