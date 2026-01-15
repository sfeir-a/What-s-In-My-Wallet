package main

import (
	"fmt"
	"log"
	"net/http"
	"os"
	"strconv"
	"time"

	"github.com/andrewsfeir/whatsinmywallet/internal/email"
	"github.com/andrewsfeir/whatsinmywallet/internal/monitor"
	"github.com/andrewsfeir/whatsinmywallet/internal/websocket"
	ws "github.com/gorilla/websocket"
	"github.com/joho/godotenv"
)

var upgrader = ws.Upgrader{
	CheckOrigin: func(r *http.Request) bool {
		return true // Allow all origins for development
	},
}

func main() {
	// Load environment variables
	if err := godotenv.Load("../../.env"); err != nil {
		log.Println("No .env file found, using defaults")
	}

	port := os.Getenv("GO_ALERT_PORT")
	if port == "" {
		port = "8081"
	}

	dbPath := os.Getenv("DATABASE_PATH")
	if dbPath == "" {
		dbPath = "../../data/finance.db"
	}

	// Initialize database
	db, err := monitor.NewDatabase(dbPath)
	if err != nil {
		log.Printf("Failed to connect to database: %v", err)
		log.Println("Alert service will run with limited functionality")
	} else {
		defer db.Close()
		log.Println("Connected to database")
	}

	// Create WebSocket hub
	hub := websocket.NewHub()
	go hub.Run()

	// Create email sender
	emailSender := email.NewSender()

	// Create and start alert engine
	if db != nil {
		alertEngine := monitor.NewAlertEngine(db)
		
		// Register callback to send alerts via WebSocket
		alertEngine.OnAlert(func(userID int, alert monitor.Alert) {
			// Send via WebSocket
			alertJSON, err := monitor.AlertToJSON(alert)
			if err != nil {
				log.Printf("Error encoding alert: %v", err)
				return
			}
			hub.SendToUser(userID, alertJSON)
			log.Printf("Alert sent to user %d: %s", userID, alert.Message)

			// Send via email
			go func() {
				userEmail, err := db.GetUserEmail(userID)
				if err != nil {
					log.Printf("Error getting user email: %v", err)
					return
				}

				subject := email.GetAlertSubject(alert.Type)
				htmlContent := email.GetAlertEmailHTML(alert.Type, alert.Message, alert.Severity)
				
				if err := emailSender.SendAlertHTML(userEmail, subject, htmlContent); err != nil {
					log.Printf("Error sending email: %v", err)
				}
			}()
		})

		// Start monitoring in background
		go alertEngine.Run(30 * time.Second)
		log.Println("Alert engine started with email notifications")
	}

	// WebSocket endpoint
	http.HandleFunc("/ws", func(w http.ResponseWriter, r *http.Request) {
		// Get user ID from query parameter (in production, validate JWT)
		userIDStr := r.URL.Query().Get("user_id")
		userID, err := strconv.Atoi(userIDStr)
		if err != nil {
			http.Error(w, "Invalid user_id", http.StatusBadRequest)
			return
		}

		conn, err := upgrader.Upgrade(w, r, nil)
		if err != nil {
			log.Printf("WebSocket upgrade error: %v", err)
			return
		}

		wsConn := websocket.NewConnection(conn)
		client := &websocket.Client{
			ID:     fmt.Sprintf("user-%d-%d", userID, time.Now().Unix()),
			UserID: userID,
			Conn:   wsConn,
			Send:   make(chan []byte, 256),
		}

		hub.Register <- client

		// Start read and write pumps
		go wsConn.WritePump(client, hub)
		go wsConn.ReadPump(client, hub)

		log.Printf("WebSocket client connected: user %d", userID)
	})

	// Health check endpoint
	http.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusOK)
		w.Write([]byte(`{"status":"healthy"}`))
	})

	addr := fmt.Sprintf(":%s", port)
	log.Printf("Go Alert Service starting on %s", addr)
	log.Printf("WebSocket endpoint: ws://localhost:%s/ws?user_id=<id>", port)
	
	if err := http.ListenAndServe(addr, nil); err != nil {
		log.Fatal(err)
	}
}
