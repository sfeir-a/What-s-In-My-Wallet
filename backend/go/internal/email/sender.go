package email

import (
	"fmt"
	"log"
	"net/smtp"
	"os"
)

// Config holds email configuration
type Config struct {
	Host     string
	Port     string
	Username string
	Password string
	From     string
}

// Sender handles sending emails
type Sender struct {
	config Config
}

// NewSender creates a new email sender
func NewSender() *Sender {
	return &Sender{
		config: Config{
			Host:     getEnv("SMTP_HOST", "smtp.gmail.com"),
			Port:     getEnv("SMTP_PORT", "587"),
			Username: getEnv("SMTP_USERNAME", ""),
			Password: getEnv("SMTP_PASSWORD", ""),
			From:     getEnv("EMAIL_FROM", "noreply@whatsinmywallet.com"),
		},
	}
}

// SendAlert sends an alert email
func (s *Sender) SendAlert(to, subject, message string) error {
	// Skip if credentials not configured
	if s.config.Username == "" || s.config.Password == "" {
		log.Println("Email credentials not configured, skipping email notification")
		return nil
	}

	// Compose email
	body := fmt.Sprintf("From: %s\r\n"+
		"To: %s\r\n"+
		"Subject: %s\r\n"+
		"\r\n"+
		"%s\r\n",
		s.config.From, to, subject, message)

	// Set up authentication
	auth := smtp.PlainAuth("", s.config.Username, s.config.Password, s.config.Host)

	// Send email
	addr := fmt.Sprintf("%s:%s", s.config.Host, s.config.Port)
	err := smtp.SendMail(addr, auth, s.config.From, []string{to}, []byte(body))
	if err != nil {
		return fmt.Errorf("failed to send email: %w", err)
	}

	log.Printf("Alert email sent to %s", to)
	return nil
}

// SendAlertHTML sends an HTML alert email
func (s *Sender) SendAlertHTML(to, subject, htmlContent string) error {
	// Skip if credentials not configured
	if s.config.Username == "" || s.config.Password == "" {
		log.Println("Email credentials not configured, skipping email notification")
		return nil
	}

	// Compose email with HTML
	body := fmt.Sprintf("From: %s\r\n"+
		"To: %s\r\n"+
		"Subject: %s\r\n"+
		"MIME-Version: 1.0\r\n"+
		"Content-Type: text/html; charset=\"UTF-8\"\r\n"+
		"\r\n"+
		"%s\r\n",
		s.config.From, to, subject, htmlContent)

	// Set up authentication
	auth := smtp.PlainAuth("", s.config.Username, s.config.Password, s.config.Host)

	// Send email
	addr := fmt.Sprintf("%s:%s", s.config.Host, s.config.Port)
	err := smtp.SendMail(addr, auth, s.config.From, []string{to}, []byte(body))
	if err != nil {
		return fmt.Errorf("failed to send email: %w", err)
	}

	log.Printf("Alert email sent to %s", to)
	return nil
}

func getEnv(key, defaultValue string) string {
	value := os.Getenv(key)
	if value == "" {
		return defaultValue
	}
	return value
}
