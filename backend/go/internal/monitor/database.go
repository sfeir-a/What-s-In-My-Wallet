package monitor

import (
	"database/sql"
	"log"
	"time"

	_ "github.com/mattn/go-sqlite3"
)

// Database handles database operations
type Database struct {
	db *sql.DB
}

// Transaction represents a database transaction
type Transaction struct {
	ID          int
	AccountID   int
	UserID      int
	Amount      float64
	Description string
	Date        time.Time
	IsPending   bool
}

// Budget represents a user's budget
type Budget struct {
	ID             int
	UserID         int
	Category       string
	MonthlyLimit   float64
	AlertThreshold float64
}

// NewDatabase creates a new database connection
func NewDatabase(dbPath string) (*Database, error) {
	db, err := sql.Open("sqlite3", dbPath)
	if err != nil {
		return nil, err
	}

	if err := db.Ping(); err != nil {
		return nil, err
	}

	return &Database{db: db}, nil
}

// Close closes the database connection
func (d *Database) Close() error {
	return d.db.Close()
}

// GetRecentTransactions gets recent unprocessed transactions
func (d *Database) GetRecentTransactions(since time.Time) ([]Transaction, error) {
	query := `
		SELECT t.id, t.account_id, t.amount, t.description, t.date, t.is_pending,
		       pi.user_id
		FROM transactions t
		JOIN accounts a ON t.account_id = a.id
		JOIN plaid_items pi ON a.plaid_item_id = pi.id
		WHERE t.date >= ?
		ORDER BY t.date DESC
	`

	rows, err := d.db.Query(query, since.Format("2006-01-02"))
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	var transactions []Transaction
	for rows.Next() {
		var t Transaction
		var dateStr string
		err := rows.Scan(
			&t.ID,
			&t.AccountID,
			&t.Amount,
			&t.Description,
			&dateStr,
			&t.IsPending,
			&t.UserID,
		)
		if err != nil {
			log.Printf("Error scanning transaction: %v", err)
			continue
		}

		t.Date, _ = time.Parse("2006-01-02", dateStr)
		transactions = append(transactions, t)
	}

	return transactions, nil
}

// GetUserBudgets gets all budgets for a user
func (d *Database) GetUserBudgets(userID int) ([]Budget, error) {
	query := `
		SELECT id, user_id, category, monthly_limit, alert_threshold
		FROM budgets
		WHERE user_id = ?
	`

	rows, err := d.db.Query(query, userID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	var budgets []Budget
	for rows.Next() {
		var b Budget
		err := rows.Scan(
			&b.ID,
			&b.UserID,
			&b.Category,
			&b.MonthlyLimit,
			&b.AlertThreshold,
		)
		if err != nil {
			continue
		}
		budgets = append(budgets, b)
	}

	return budgets, nil
}

// GetMonthlySpending gets spending for current month by category
func (d *Database) GetMonthlySpending(userID int, category string) (float64, error) {
	now := time.Now()
	monthStart := time.Date(now.Year(), now.Month(), 1, 0, 0, 0, 0, time.UTC)

	query := `
		SELECT COALESCE(SUM(ABS(t.amount)), 0)
		FROM transactions t
		JOIN accounts a ON t.account_id = a.id
		JOIN plaid_items pi ON a.plaid_item_id = pi.id
		WHERE pi.user_id = ?
		  AND (t.ml_category = ? OR t.category = ?)
		  AND t.date >= ?
		  AND t.is_pending = 0
	`

	var total float64
	err := d.db.QueryRow(query, userID, category, category, monthStart.Format("2006-01-02")).Scan(&total)
	return total, err
}

// CreateAlert creates a new alert in the database
func (d *Database) CreateAlert(userID int, alertType, message string) error {
	query := `
		INSERT INTO alerts (user_id, type, message, is_read, created_at)
		VALUES (?, ?, ?, 0, datetime('now'))
	`

	_, err := d.db.Exec(query, userID, alertType, message)
	return err
}

// GetUserEmail gets a user's email address
func (d *Database) GetUserEmail(userID int) (string, error) {
	query := `SELECT email FROM users WHERE id = ?`
	
	var email string
	err := d.db.QueryRow(query, userID).Scan(&email)
	return email, err
}
