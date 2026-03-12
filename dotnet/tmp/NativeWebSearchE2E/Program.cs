using GitHub.Copilot.SDK;

var cliPath = Environment.GetEnvironmentVariable("COPILOT_CLI_PATH")?.Trim();
if (string.IsNullOrEmpty(cliPath))
{
    Console.Error.WriteLine("COPILOT_CLI_PATH must be set");
    return 1;
}

var model = Environment.GetEnvironmentVariable("COPILOT_MODEL");
if (string.IsNullOrWhiteSpace(model))
{
    model = "capi-dev-gpt-5.2";
}

Console.WriteLine($"Using CLI from {cliPath}");
Console.WriteLine($"Using model {model}");

await using var client = new CopilotClient(new CopilotClientOptions
{
    CliPath = cliPath,
    LogLevel = "info",
});
await using var session = await client.CreateSessionAsync(new SessionConfig
{
    Model = model,
    Tools =
    [
        NativeToolFactory.Create(
            "web_search",
            "Search the web",
            new Dictionary<string, object?> { ["external_web_access"] = false })
    ],
    AvailableTools = ["web_search"],
    OnPermissionRequest = PermissionHandler.ApproveAll,
});

var response = await session.SendAndWaitAsync(
    new MessageOptions
    {
        Prompt = "Using the web_search tool, answer this question about the GitHub Copilot SDK: " +
                 "What class do you instantiate to connect to the Copilot CLI, and what protocol " +
                 "does it use to communicate with the CLI server?"
    },
    timeout: TimeSpan.FromSeconds(120));

var content = response?.Data?.Content;
if (string.IsNullOrWhiteSpace(content))
{
    Console.Error.WriteLine("No assistant response received");
    return 1;
}

Console.WriteLine();
Console.WriteLine(content);

var normalized = content.ToLowerInvariant();
if (!normalized.Contains("copilotclient"))
{
    Console.Error.WriteLine("Response did not mention CopilotClient");
    return 1;
}

if (!normalized.Contains("json-rpc") && !normalized.Contains("stdio") && !normalized.Contains("tcp"))
{
    Console.Error.WriteLine("Response did not mention JSON-RPC/stdio/TCP");
    return 1;
}

return 0;
