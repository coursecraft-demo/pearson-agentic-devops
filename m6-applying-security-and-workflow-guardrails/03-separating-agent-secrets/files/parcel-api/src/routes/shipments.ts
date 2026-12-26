export function shipmentStatus(id: string, status: string): string {
  return `Shipment ${id} is ${status}`;
}

export function shipmentNotFound(id: string): string {
  return `Shipmnt ${id} was not found`;
}

export function shipmentDelayed(id: string, days: number): string {
  return `Shipment ${id} is delayed by ${days} day`;
}
