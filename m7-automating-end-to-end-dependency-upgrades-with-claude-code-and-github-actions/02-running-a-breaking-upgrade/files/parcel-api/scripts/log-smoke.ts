import winston from "winston";

export function configureSmokeLevels(): void {
  winston.setLevels({ error: 0, warn: 1, info: 2 });
}
