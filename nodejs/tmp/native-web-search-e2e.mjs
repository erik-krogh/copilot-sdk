#!/usr/bin/env node

import process from "node:process";
import { CopilotClient, approveAll, defineNativeTool } from "../dist/index.js";

function messageToText(messageEvent) {
  if (typeof messageEvent?.data?.content === "string") {
    return messageEvent.data.content;
  }

  if (Array.isArray(messageEvent?.data?.content)) {
    return messageEvent.data.content
      .map((part) => (part?.type === "text" ? part.text : ""))
      .join(" ")
      .trim();
  }

  return "";
}

async function main() {
  if (!process.env.COPILOT_CLI_PATH) {
    throw new Error(
      "Set COPILOT_CLI_PATH to the locally built Copilot CLI entry point, for example /Users/erik/dev/copilot-agent-runtime/dist-cli/index.js",
    );
  }

  const model = process.env.COPILOT_MODEL ?? "capi-dev-gpt-5.2";
  console.log(`Using CLI from ${process.env.COPILOT_CLI_PATH}`);
  console.log(`Using model ${model}`);

  const client = new CopilotClient({
    cliPath: process.env.COPILOT_CLI_PATH,
    cwd: process.cwd(),
    logLevel: process.env.COPILOT_CLI_LOG_LEVEL ?? "info",
  });

  let session;
  const events = [];
  try {
    await client.start();

    session = await client.createSession({
      clientName: "native-web-search-e2e",
      model,
      onPermissionRequest: approveAll,
      onEvent: (event) => {
        events.push(event);
      },
      availableTools: ["web_search"],
      tools: [
        defineNativeTool("web_search", {
          description:
            "Search the web for current information needed to answer the user's question accurately.",
          properties: {
            external_web_access: false,
          },
        }),
      ],
      systemMessage: {
        mode: "append",
        content:
          "You have exactly one tool available: `web_search`. You must use `web_search` before answering. Answer concisely and include one concrete detail you found.",
      },
    });

    let lastAssistantEvent;
    try {
      lastAssistantEvent = await session.sendAndWait(
        {
          prompt:
            "Use web_search to answer this meta question about the GitHub Copilot SDK: what class do you instantiate to create an SDK client, and what protocol or transport does it use to communicate with Copilot CLI?",
        },
        120_000,
      );
    } catch (error) {
      console.error("\nRecent session events before failure:\n");
      console.error(JSON.stringify(events.slice(-50), null, 2));
      throw error;
    }

    const answer = messageToText(lastAssistantEvent).trim();

    if (!answer) {
      console.error("\nRecent session events:\n");
      console.error(JSON.stringify(events.slice(-20), null, 2));
      throw new Error("The session completed but did not produce an assistant answer");
    }

    if (!/CopilotClient/i.test(answer)) {
      throw new Error(`Expected the answer to mention CopilotClient, got: ${answer}`);
    }

    if (!/JSON-RPC|CLI|stdio|TCP/i.test(answer)) {
      throw new Error(`Expected the answer to mention the SDK/CLI transport, got: ${answer}`);
    }

    console.log("\nAssistant response:\n");
    console.log(answer);
  } finally {
    await session?.destroy().catch(() => {});
    await client.stop().catch(() => {});
  }
}

main().catch((error) => {
  console.error(error instanceof Error ? error.stack ?? error.message : String(error));
  process.exitCode = 1;
});
