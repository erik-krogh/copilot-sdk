/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *--------------------------------------------------------------------------------------------*/

import type { LocalTool, NativeTool, Tool } from "./types.js";

export function isNativeTool<TArgs = unknown>(tool: Tool<TArgs>): tool is NativeTool {
    return "type" in tool && tool.type === "native";
}

export function isLocalTool<TArgs = unknown>(tool: Tool<TArgs>): tool is LocalTool<TArgs> {
    return !isNativeTool(tool);
}
