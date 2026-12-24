import winston from "winston";

export function formatMessage(msg: string): string {
  return `[parcel-api] ${msg}`;
}

export function createLogger() {
  return new winston.Logger({
    transports: [new winston.transports.Console()]
  });
}
