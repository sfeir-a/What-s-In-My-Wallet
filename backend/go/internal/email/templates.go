package email

import (
	"fmt"
	"time"
)

// GetAlertEmailHTML returns HTML template for alert emails
func GetAlertEmailHTML(alertType, message string, severity string) string {
	severityColor := getSeverityColor(severity)
	severityLabel := getSeverityLabel(severity)

	return fmt.Sprintf(`
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .container { max-width: 600px; margin: 0 auto; padding: 20px; }
        .header { background-color: #0ea5e9; color: white; padding: 20px; text-align: center; }
        .content { background-color: #f9fafb; padding: 20px; border: 1px solid #e5e7eb; }
        .alert-box { background-color: %s; color: white; padding: 15px; border-radius: 5px; margin: 20px 0; }
        .footer { text-align: center; padding: 20px; color: #6b7280; font-size: 14px; }
        .button { background-color: #0ea5e9; color: white; padding: 12px 24px; text-decoration: none; 
                  border-radius: 5px; display: inline-block; margin: 10px 0; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>💰 WhatsInMyWallet Alert</h1>
        </div>
        <div class="content">
            <div class="alert-box">
                <h2>%s Alert</h2>
                <p><strong>%s</strong></p>
            </div>
            <p>This is an automated alert from your WhatsInMyWallet dashboard.</p>
            <p><strong>Time:</strong> %s</p>
            <p>Please log in to your dashboard to view more details and manage your finances.</p>
            <a href="http://localhost:3000" class="button">View Dashboard</a>
        </div>
        <div class="footer">
            <p>WhatsInMyWallet - Personal Finance Analytics</p>
            <p>You received this email because you have alerts enabled for your account.</p>
        </div>
    </div>
</body>
</html>
	`, severityColor, severityLabel, message, time.Now().Format("January 2, 2006 at 3:04 PM"))
}

func getSeverityColor(severity string) string {
	switch severity {
	case "critical":
		return "#dc2626"
	case "warning":
		return "#f59e0b"
	case "info":
		return "#0ea5e9"
	default:
		return "#6b7280"
	}
}

func getSeverityLabel(severity string) string {
	switch severity {
	case "critical":
		return "🚨 Critical"
	case "warning":
		return "⚠️ Warning"
	case "info":
		return "ℹ️ Info"
	default:
		return "📢 Alert"
	}
}

// GetAlertSubject returns the email subject for an alert
func GetAlertSubject(alertType string) string {
	switch alertType {
	case "budget_exceeded":
		return "Budget Exceeded - WhatsInMyWallet"
	case "budget_warning":
		return "Budget Warning - WhatsInMyWallet"
	case "unusual_transaction":
		return "Unusual Transaction Detected - WhatsInMyWallet"
	case "large_transaction":
		return "Large Transaction Alert - WhatsInMyWallet"
	default:
		return "Financial Alert - WhatsInMyWallet"
	}
}
