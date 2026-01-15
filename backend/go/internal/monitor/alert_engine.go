package monitor

import (
	"encoding/json"
	"fmt"
	"log"
	"math"
	"time"
)

// AlertEngine monitors transactions and triggers alerts
type AlertEngine struct {
	db                  *Database
	lastCheck           time.Time
	userAverages        map[int]float64
	alertCallbacks      []func(userID int, alert Alert)
}

// Alert represents an alert to be sent
type Alert struct {
	Type      string    `json:"type"`
	Message   string    `json:"message"`
	Timestamp time.Time `json:"timestamp"`
	Severity  string    `json:"severity"` // info, warning, critical
}

// NewAlertEngine creates a new alert engine
func NewAlertEngine(db *Database) *AlertEngine {
	return &AlertEngine{
		db:             db,
		lastCheck:      time.Now().Add(-24 * time.Hour),
		userAverages:   make(map[int]float64),
		alertCallbacks: make([]func(int, Alert), 0),
	}
}

// OnAlert registers a callback for when alerts are triggered
func (ae *AlertEngine) OnAlert(callback func(userID int, alert Alert)) {
	ae.alertCallbacks = append(ae.alertCallbacks, callback)
}

// triggerAlert fires all registered callbacks
func (ae *AlertEngine) triggerAlert(userID int, alert Alert) {
	// Save to database
	ae.db.CreateAlert(userID, alert.Type, alert.Message)

	// Fire callbacks
	for _, callback := range ae.alertCallbacks {
		go callback(userID, alert)
	}
}

// Run starts the alert monitoring loop
func (ae *AlertEngine) Run(interval time.Duration) {
	ticker := time.NewTicker(interval)
	defer ticker.Stop()

	for range ticker.C {
		ae.checkForAlerts()
	}
}

// checkForAlerts checks for unusual transactions and budget overruns
func (ae *AlertEngine) checkForAlerts() {
	// Get recent transactions
	transactions, err := ae.db.GetRecentTransactions(ae.lastCheck)
	if err != nil {
		log.Printf("Error getting recent transactions: %v", err)
		return
	}

	// Update last check time
	ae.lastCheck = time.Now()

	// Check each transaction
	for _, txn := range transactions {
		// Check for unusual amounts
		ae.checkUnusualTransaction(txn)

		// Check for large transactions
		ae.checkLargeTransaction(txn)
	}

	// Check budget status for unique users
	usersSeen := make(map[int]bool)
	for _, txn := range transactions {
		if !usersSeen[txn.UserID] {
			usersSeen[txn.UserID] = true
			ae.checkBudgets(txn.UserID)
		}
	}
}

// checkUnusualTransaction checks if a transaction is unusually large
func (ae *AlertEngine) checkUnusualTransaction(txn Transaction) {
	// Calculate user's average transaction amount
	avg, ok := ae.userAverages[txn.UserID]
	if !ok {
		avg = 50.0 // Default average
		ae.userAverages[txn.UserID] = avg
	}

	amount := math.Abs(txn.Amount)

	// Alert if transaction is more than 3x average
	if amount > avg*3 && amount > 100 {
		alert := Alert{
			Type:      "unusual_transaction",
			Message:   fmt.Sprintf("Unusual transaction detected: $%.2f at %s", amount, txn.Description),
			Timestamp: time.Now(),
			Severity:  "warning",
		}
		ae.triggerAlert(txn.UserID, alert)
	}
}

// checkLargeTransaction checks if a transaction exceeds a threshold
func (ae *AlertEngine) checkLargeTransaction(txn Transaction) {
	amount := math.Abs(txn.Amount)

	// Alert for transactions over $500
	if amount > 500 {
		alert := Alert{
			Type:      "large_transaction",
			Message:   fmt.Sprintf("Large transaction: $%.2f at %s", amount, txn.Description),
			Timestamp: time.Now(),
			Severity:  "info",
		}
		ae.triggerAlert(txn.UserID, alert)
	}
}

// checkBudgets checks budget status for a user
func (ae *AlertEngine) checkBudgets(userID int) {
	budgets, err := ae.db.GetUserBudgets(userID)
	if err != nil {
		log.Printf("Error getting budgets for user %d: %v", userID, err)
		return
	}

	for _, budget := range budgets {
		spent, err := ae.db.GetMonthlySpending(userID, budget.Category)
		if err != nil {
			continue
		}

		percentage := spent / budget.MonthlyLimit

		// Alert if exceeded
		if percentage >= 1.0 {
			alert := Alert{
				Type:      "budget_exceeded",
				Message:   fmt.Sprintf("Budget exceeded for %s: $%.2f / $%.2f", budget.Category, spent, budget.MonthlyLimit),
				Timestamp: time.Now(),
				Severity:  "critical",
			}
			ae.triggerAlert(userID, alert)
		} else if percentage >= budget.AlertThreshold {
			// Alert if approaching limit
			alert := Alert{
				Type:      "budget_warning",
				Message:   fmt.Sprintf("Approaching budget limit for %s: $%.2f / $%.2f (%.0f%%)", budget.Category, spent, budget.MonthlyLimit, percentage*100),
				Timestamp: time.Now(),
				Severity:  "warning",
			}
			ae.triggerAlert(userID, alert)
		}
	}
}

// AlertToJSON converts an alert to JSON
func AlertToJSON(alert Alert) ([]byte, error) {
	return json.Marshal(alert)
}
