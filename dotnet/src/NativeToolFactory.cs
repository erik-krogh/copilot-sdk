/*---------------------------------------------------------------------------------------------
 *  Copyright (c) Microsoft Corporation. All rights reserved.
 *--------------------------------------------------------------------------------------------*/

using Microsoft.Extensions.AI;
using System.Collections.ObjectModel;

namespace GitHub.Copilot.SDK;

/// <summary>
/// Factory helpers for provider-hosted/native tools.
/// </summary>
public static class NativeToolFactory
{
    internal const string TypePropertyName = "type";
    internal const string NativePropertiesPropertyName = "nativeProperties";

    private static string ThrowOnNativeInvocation() => throw new InvalidOperationException(
        "Native tools are executed by the model provider and should not be invoked locally.");

    /// <summary>
    /// Creates a provider-hosted/native tool definition.
    /// </summary>
    /// <remarks>
    /// The returned <see cref="AIFunction"/> is used only as a transport for the tool definition.
    /// Execution happens on the model provider side via the Responses API rather than in-process.
    /// </remarks>
    public static AIFunction Create(
        string name,
        string? description = null,
        IReadOnlyDictionary<string, object?>? properties = null,
        bool overridesBuiltInTool = false)
    {
        var additionalProperties = new Dictionary<string, object?>
        {
            [TypePropertyName] = "native",
        };

        if (properties is not null)
        {
            additionalProperties[NativePropertiesPropertyName] = new Dictionary<string, object?>(properties);
        }

        if (overridesBuiltInTool)
        {
            additionalProperties["is_override"] = true;
        }

        Func<string> placeholder = ThrowOnNativeInvocation;

        return AIFunctionFactory.Create(
            (Delegate)placeholder,
            new AIFunctionFactoryOptions
            {
                Name = name,
                Description = description ?? string.Empty,
                AdditionalProperties = new ReadOnlyDictionary<string, object?>(additionalProperties),
            });
    }

    internal static bool IsNativeTool(AIFunction function) =>
        function.AdditionalProperties.TryGetValue(TypePropertyName, out var value) &&
        value is string type &&
        string.Equals(type, "native", StringComparison.Ordinal);

    internal static Dictionary<string, object?>? GetNativeProperties(AIFunction function)
    {
        if (!function.AdditionalProperties.TryGetValue(NativePropertiesPropertyName, out var value) || value is null)
        {
            return null;
        }

        if (value is IReadOnlyDictionary<string, object?> readOnlyDictionary)
        {
            return new Dictionary<string, object?>(readOnlyDictionary);
        }

        if (value is IDictionary<string, object?> dictionary)
        {
            return new Dictionary<string, object?>(dictionary);
        }

        return null;
    }
}
