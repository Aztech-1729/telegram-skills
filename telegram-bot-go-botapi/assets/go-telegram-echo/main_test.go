package main

import (
	"context"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"github.com/go-telegram/bot"
	"github.com/go-telegram/bot/models"
)

// This checks the pinned SDK's receiver, using no Bot API requests or polling.
// In v1.32.0, secret/JSON rejection still returns implicit HTTP 200.
func TestWebhookReceiverBoundaries(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	updates := make(chan *models.Update, 1)
	errorsSeen := make(chan error, 4)
	b, err := bot.New("123456:offline-placeholder", bot.WithSkipGetMe(),
		bot.WithWebhookSecretToken("offline-secret"), bot.WithNotAsyncHandlers(),
		bot.WithErrorsHandler(func(err error) { errorsSeen <- err }),
		bot.WithDefaultHandler(func(_ context.Context, _ *bot.Bot, update *models.Update) { updates <- update }))
	if err != nil {
		t.Fatal(err)
	}
	done := make(chan struct{})
	go func() { b.StartWebhook(ctx); close(done) }()
	t.Cleanup(func() {
		cancel()
		select {
		case <-done:
		case <-time.After(time.Second):
			t.Error("webhook workers did not stop")
		}
	})
	for _, tc := range []struct{ name, secret, body string }{
		{"missing secret", "", `{"update_id":1}`},
		{"wrong secret", "wrong", `{"update_id":1}`},
		{"malformed JSON", "offline-secret", `{invalid`},
	} {
		t.Run(tc.name, func(t *testing.T) {
			req := httptest.NewRequest(http.MethodPost, "/updates", strings.NewReader(tc.body))
			req.Header.Set("X-Telegram-Bot-Api-Secret-Token", tc.secret)
			response := httptest.NewRecorder()
			b.WebhookHandler().ServeHTTP(response, req)
			if response.Code != http.StatusOK {
				t.Fatalf("SDK response policy changed: got %d; recheck deployment guidance", response.Code)
			}
			select {
			case <-errorsSeen:
			default:
				t.Fatal("invalid request did not reach error hook")
			}
			select {
			case <-updates:
				t.Fatal("invalid request reached the business handler")
			default:
			}
		})
	}
	req := httptest.NewRequest(http.MethodPost, "/updates", strings.NewReader(`{"update_id":2,"message":{"message_id":3,"date":1,"chat":{"id":10,"type":"private"},"text":"hello"}}`))
	req.Header.Set("X-Telegram-Bot-Api-Secret-Token", "offline-secret")
	// StartWebhook may not have registered its run yet. A 503 means no
	// handoff occurred; retry only this explicit rejection with a fresh body.
	deadline := time.Now().Add(time.Second)
	for {
		response := httptest.NewRecorder()
		b.WebhookHandler().ServeHTTP(response, req)
		if response.Code == http.StatusOK {
			break
		}
		if response.Code != http.StatusServiceUnavailable || time.Now().After(deadline) {
			t.Fatalf("accepted update: unexpected HTTP %d", response.Code)
		}
		select {
		case <-errorsSeen:
		default:
		}
		time.Sleep(time.Millisecond)
		req = httptest.NewRequest(http.MethodPost, "/updates", strings.NewReader(`{"update_id":2,"message":{"message_id":3,"date":1,"chat":{"id":10,"type":"private"},"text":"hello"}}`))
		req.Header.Set("X-Telegram-Bot-Api-Secret-Token", "offline-secret")
	}
	select {
	case update := <-updates:
		if update.ID != 2 || update.Message == nil || update.Message.Text != "hello" {
			t.Fatalf("incorrect decoded update: %#v", update)
		}
	case <-time.After(time.Second):
		t.Fatal("accepted update did not reach the handler")
	}
}

func TestCommandEntityMatchingRequiresExplicitMentionPolicy(t *testing.T) {
	selected := ""
	b, err := bot.New("123456:offline-placeholder", bot.WithSkipGetMe(), bot.WithNotAsyncHandlers(),
		bot.WithDefaultHandler(func(context.Context, *bot.Bot, *models.Update) { selected = "fallback" }))
	if err != nil {
		t.Fatal(err)
	}
	b.RegisterHandler(bot.HandlerTypeMessageText, "start", bot.MatchTypeCommandStartOnly,
		func(context.Context, *bot.Bot, *models.Update) { selected = "start" })
	for _, tc := range []struct {
		text, want string
		length     int
	}{
		{"/start details", "start", 6},
		{"/start@ExampleBot details", "fallback", 17},
	} {
		b.ProcessUpdate(context.Background(), &models.Update{Message: &models.Message{
			Text: tc.text, Entities: []models.MessageEntity{{Type: models.MessageEntityTypeBotCommand, Offset: 0, Length: tc.length}},
		}})
		if selected != tc.want {
			t.Fatalf("command %q selected %q, want %q", tc.text, selected, tc.want)
		}
	}
	b.RegisterHandler(bot.HandlerTypeMessageText, "start@ExampleBot", bot.MatchTypeCommandStartOnly,
		func(context.Context, *bot.Bot, *models.Update) { selected = "mentioned" })
	b.ProcessUpdate(context.Background(), &models.Update{Message: &models.Message{
		Text: "/start@ExampleBot details", Entities: []models.MessageEntity{{Type: models.MessageEntityTypeBotCommand, Offset: 0, Length: 17}},
	}})
	if selected != "mentioned" {
		t.Fatalf("explicit mention route selected %q", selected)
	}
}

// A valid request without a running webhook worker must not be acknowledged.
func TestWebhookWithoutRunningReceiverReturns503(t *testing.T) {
	b, err := bot.New("123456:offline-placeholder", bot.WithSkipGetMe(),
		bot.WithWebhookSecretToken("offline-secret"),
		bot.WithErrorsHandler(func(error) {}),
		bot.WithDefaultHandler(func(context.Context, *bot.Bot, *models.Update) {
			t.Error("update reached handler without an active receiver")
		}))
	if err != nil {
		t.Fatal(err)
	}
	req := httptest.NewRequest(http.MethodPost, "/updates", strings.NewReader(`{"update_id":42}`))
	req.Header.Set("X-Telegram-Bot-Api-Secret-Token", "offline-secret")
	response := httptest.NewRecorder()
	b.WebhookHandler().ServeHTTP(response, req)
	if response.Code != http.StatusServiceUnavailable {
		t.Fatalf("got HTTP %d, want 503 for unavailable receiver", response.Code)
	}
}

func TestShutdownGraceKeepsDispatchedHandlerContextAlive(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	started := make(chan context.Context, 1)
	release := make(chan struct{})
	b, err := bot.New("123456:offline-placeholder", bot.WithSkipGetMe(),
		bot.WithShutdownGrace(5*time.Second), bot.WithErrorsHandler(func(error) {}),
		bot.WithDefaultHandler(func(handlerCtx context.Context, _ *bot.Bot, _ *models.Update) {
			started <- handlerCtx
			<-release
		}))
	if err != nil {
		t.Fatal(err)
	}
	defer close(release)
	done := make(chan struct{})
	go func() { b.StartWebhook(ctx); close(done) }()
	deadline := time.Now().Add(time.Second)
	for {
		req := httptest.NewRequest(http.MethodPost, "/updates", strings.NewReader(`{"update_id":43}`))
		response := httptest.NewRecorder()
		b.WebhookHandler().ServeHTTP(response, req)
		if response.Code == http.StatusOK {
			break
		}
		if response.Code != http.StatusServiceUnavailable || time.Now().After(deadline) {
			t.Fatalf("webhook startup: HTTP %d", response.Code)
		}
		time.Sleep(time.Millisecond)
	}
	var handlerCtx context.Context
	select {
	case handlerCtx = <-started:
	case <-time.After(time.Second):
		t.Fatal("handler did not start")
	}
	cancel()
	// Cancellation should stop the receiver, not immediately cancel this
	// dispatched handler's context. Check a fresh request is rejected first.
	req := httptest.NewRequest(http.MethodPost, "/updates", strings.NewReader(`{"update_id":44}`))
	response := httptest.NewRecorder()
	b.WebhookHandler().ServeHTTP(response, req)
	if response.Code != http.StatusServiceUnavailable {
		t.Fatalf("post-cancellation webhook: HTTP %d", response.Code)
	}
	if err := handlerCtx.Err(); err != nil {
		t.Fatalf("handler context canceled before grace: %v", err)
	}
	select {
	case <-done:
		t.Fatal("receiver returned before dispatched handler finished")
	default:
	}
}
