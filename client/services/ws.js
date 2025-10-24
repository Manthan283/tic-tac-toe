// WebSocket helper. Connects to ws://backend/ws/{room_id}?token=...
export function createWs(roomId, token, onMessage, onClose) {
  const BACKEND_WS = (process.env.BACKEND_WS || "ws://localhost:8000");
  const ws = new WebSocket(`${BACKEND_WS}/ws/${roomId}?token=${token}`);
  ws.onopen = () => console.log("ws open");
  ws.onmessage = (ev) => {
    try {
      const data = JSON.parse(ev.data);
      onMessage(data);
    } catch (e) {
      console.warn("invalid ws msg", e);
    }
  };
  ws.onclose = onClose;
  ws.onerror = (e) => console.warn("ws error", e.message);
  return ws;
}
