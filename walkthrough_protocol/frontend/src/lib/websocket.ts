import type { WalkthroughIncoming, WalkthroughOutgoing } from "./types";

export class WalkthroughSocket {
  private ws: WebSocket | null = null;
  private url: string;
  private listeners: Set<(msg: WalkthroughIncoming) => void> = new Set();
  private openListeners: Set<() => void> = new Set();
  private closeListeners: Set<() => void> = new Set();

  constructor(path: string) {
    const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
    this.url = `${proto}//${window.location.host}${path}`;
  }

  connect(): void {
    this.ws = new WebSocket(this.url);
    this.ws.onopen = () => this.openListeners.forEach((cb) => cb());
    this.ws.onclose = () => this.closeListeners.forEach((cb) => cb());
    this.ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data) as WalkthroughIncoming;
        this.listeners.forEach((cb) => cb(msg));
      } catch (err) {
        console.error("ws parse error", err, ev.data);
      }
    };
  }

  send(msg: WalkthroughOutgoing | Record<string, unknown>): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(msg));
    }
  }

  onMessage(cb: (msg: WalkthroughIncoming) => void): () => void {
    this.listeners.add(cb);
    return () => this.listeners.delete(cb);
  }

  onOpen(cb: () => void): () => void {
    this.openListeners.add(cb);
    return () => this.openListeners.delete(cb);
  }

  onClose(cb: () => void): () => void {
    this.closeListeners.add(cb);
    return () => this.closeListeners.delete(cb);
  }

  close(): void {
    this.ws?.close();
  }
}
