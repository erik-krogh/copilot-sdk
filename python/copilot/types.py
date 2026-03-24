"""
Compatibility re-exports for older ``copilot.types`` imports.
"""

from __future__ import annotations

from typing import Literal, NotRequired, TypedDict

from .client import (
    ConnectionState,
    ExternalServerConfig,
    GetAuthStatusResponse,
    GetStatusResponse,
    ModelBilling,
    ModelCapabilities,
    ModelInfo,
    ModelLimits,
    ModelPolicy,
    ModelSupports,
    PingResponse,
    SessionContext,
    SessionListFilter,
    SessionMetadata,
    StopError,
    SubprocessConfig,
    TelemetryConfig,
)
from .generated.session_events import PermissionRequest, SessionEvent
from .session import (
    SYSTEM_PROMPT_SECTIONS,
    Attachment,
    AzureProviderOptions,
    CustomAgentConfig,
    FileAttachment,
    InfiniteSessionConfig,
    MCPLocalServerConfig,
    MCPRemoteServerConfig,
    MCPServerConfig,
    PermissionHandler,
    PermissionRequestResult,
    ProviderConfig,
    ReasoningEffort,
    ResumeSessionConfig,
    SectionOverride,
    SectionOverrideAction,
    SectionTransformFn,
    Selection,
    SelectionAttachment,
    SelectionRange,
    SessionConfig,
    SystemMessageAppendConfig,
    SystemMessageConfig,
    SystemMessageCustomizeConfig,
    SystemMessageReplaceConfig,
    SystemPromptSection,
)
from .tools import Tool, ToolBinaryResult, ToolHandler, ToolInvocation, ToolResult, ToolResultType


class MessageOptions(TypedDict):
    """Backward-compatible message options type."""

    prompt: str
    attachments: NotRequired[list[Attachment]]
    mode: NotRequired[Literal["enqueue", "immediate"]]


__all__ = [
    "Attachment",
    "AzureProviderOptions",
    "ConnectionState",
    "CustomAgentConfig",
    "ExternalServerConfig",
    "FileAttachment",
    "GetAuthStatusResponse",
    "GetStatusResponse",
    "InfiniteSessionConfig",
    "MCPLocalServerConfig",
    "MCPRemoteServerConfig",
    "MCPServerConfig",
    "MessageOptions",
    "ModelBilling",
    "ModelCapabilities",
    "ModelInfo",
    "ModelLimits",
    "ModelPolicy",
    "ModelSupports",
    "PermissionHandler",
    "PermissionRequest",
    "PermissionRequestResult",
    "PingResponse",
    "ProviderConfig",
    "ReasoningEffort",
    "ResumeSessionConfig",
    "SectionOverride",
    "SectionOverrideAction",
    "SectionTransformFn",
    "Selection",
    "SelectionAttachment",
    "SelectionRange",
    "SessionConfig",
    "SessionContext",
    "SessionEvent",
    "SessionListFilter",
    "SessionMetadata",
    "StopError",
    "SubprocessConfig",
    "SYSTEM_PROMPT_SECTIONS",
    "SystemMessageAppendConfig",
    "SystemMessageConfig",
    "SystemMessageCustomizeConfig",
    "SystemMessageReplaceConfig",
    "SystemPromptSection",
    "TelemetryConfig",
    "Tool",
    "ToolBinaryResult",
    "ToolHandler",
    "ToolInvocation",
    "ToolResult",
    "ToolResultType",
]
