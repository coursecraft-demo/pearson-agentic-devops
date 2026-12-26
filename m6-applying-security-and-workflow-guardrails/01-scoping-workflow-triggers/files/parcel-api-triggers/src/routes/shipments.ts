export function formatDeliveryDate(isoDate: string): string {
  return new Date(isoDate).toUTCString();
}
