package websocket

import (
	"sync"
)

// Client represents a connected WebSocket client
type Client struct {
	ID     string
	UserID int
	Conn   *Connection
	Send   chan []byte
}

// Hub maintains active clients and broadcasts messages
type Hub struct {
	clients    map[*Client]bool
	broadcast  chan Message
	Register   chan *Client
	Unregister chan *Client
	mu         sync.RWMutex
}

// Message represents a message to be sent to clients
type Message struct {
	UserID  int
	Payload []byte
}

// NewHub creates a new Hub instance
func NewHub() *Hub {
	return &Hub{
		clients:    make(map[*Client]bool),
		broadcast:  make(chan Message, 256),
		Register:   make(chan *Client),
		Unregister: make(chan *Client),
	}
}

// Run starts the hub's main loop
func (h *Hub) Run() {
	for {
		select {
		case client := <-h.Register:
			h.mu.Lock()
			h.clients[client] = true
			h.mu.Unlock()

		case client := <-h.Unregister:
			h.mu.Lock()
			if _, ok := h.clients[client]; ok {
				delete(h.clients, client)
				close(client.Send)
			}
			h.mu.Unlock()

		case message := <-h.broadcast:
			h.mu.RLock()
			for client := range h.clients {
				// Only send to clients with matching UserID
				if client.UserID == message.UserID {
					select {
					case client.Send <- message.Payload:
					default:
						// Client's send channel is full, remove it
						h.mu.RUnlock()
						h.mu.Lock()
						close(client.Send)
						delete(h.clients, client)
						h.mu.Unlock()
						h.mu.RLock()
					}
				}
			}
			h.mu.RUnlock()
		}
	}
}

// SendToUser sends a message to all clients of a specific user
func (h *Hub) SendToUser(userID int, payload []byte) {
	h.broadcast <- Message{
		UserID:  userID,
		Payload: payload,
	}
}
