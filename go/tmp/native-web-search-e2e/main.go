package main

import (
	"context"
	"fmt"
	"os"
	"strings"
	"time"

	copilot "github.com/github/copilot-sdk/go"
)

func main() {
	cliPath := strings.TrimSpace(os.Getenv("COPILOT_CLI_PATH"))
	if cliPath == "" {
		fmt.Fprintln(os.Stderr, "COPILOT_CLI_PATH must be set")
		os.Exit(1)
	}

	model := os.Getenv("COPILOT_MODEL")
	if model == "" {
		model = "capi-dev-gpt-5.2"
	}

	fmt.Printf("Using CLI from %s\n", cliPath)
	fmt.Printf("Using model %s\n", model)

	client := copilot.NewClient(&copilot.ClientOptions{
		CLIPath: cliPath,
	})
	if err := client.Start(context.Background()); err != nil {
		fmt.Fprintf(os.Stderr, "failed to start client: %v\n", err)
		os.Exit(1)
	}
	defer func() {
		client.ForceStop()
	}()

	session, err := client.CreateSession(context.Background(), &copilot.SessionConfig{
		Model: model,
		Tools: []copilot.Tool{
			copilot.DefineNativeTool(
				"web_search",
				"Search the web",
				map[string]any{"external_web_access": false},
			),
		},
		AvailableTools:      []string{"web_search"},
		OnPermissionRequest: copilot.PermissionHandler.ApproveAll,
	})
	if err != nil {
		fmt.Fprintf(os.Stderr, "failed to create session: %v\n", err)
		os.Exit(1)
	}
	defer session.Disconnect()

	ctx, cancel := context.WithTimeout(context.Background(), 120*time.Second)
	defer cancel()

	response, err := session.SendAndWait(ctx, copilot.MessageOptions{
		Prompt: "Using the web_search tool, answer this question about the GitHub Copilot SDK: " +
			"What class do you instantiate to connect to the Copilot CLI, and what protocol " +
			"does it use to communicate with the CLI server?",
	})
	if err != nil {
		fmt.Fprintf(os.Stderr, "send_and_wait failed: %v\n", err)
		os.Exit(1)
	}

	if response == nil || response.Data.Content == nil || *response.Data.Content == "" {
		fmt.Fprintln(os.Stderr, "no assistant response received")
		os.Exit(1)
	}

	content := *response.Data.Content
	fmt.Println()
	fmt.Println(content)

	normalized := strings.ToLower(content)
	if !strings.Contains(normalized, "copilotclient") {
		fmt.Fprintln(os.Stderr, "response did not mention CopilotClient")
		os.Exit(1)
	}
	if !strings.Contains(normalized, "json-rpc") && !strings.Contains(normalized, "stdio") && !strings.Contains(normalized, "tcp") {
		fmt.Fprintln(os.Stderr, "response did not mention JSON-RPC/stdio/TCP")
		os.Exit(1)
	}
}
