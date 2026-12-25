declare module "winston" {
  export interface ConsoleTransportOptions {
    colorize?: boolean;
    timestamp?: boolean;
  }
  export class ConsoleTransport {
    constructor(options?: ConsoleTransportOptions);
  }
  export class Logger {
    constructor(options?: { transports?: ConsoleTransport[] });
  }
  export const transports: {
    Console: typeof ConsoleTransport;
  };
  const winston: {
    Logger: typeof Logger;
    transports: typeof transports;
  };
  export default winston;
}
