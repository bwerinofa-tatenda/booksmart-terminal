using System.Globalization;
using System.Text.Json;
using System.Text.Json.Serialization;
using Serilog.Events;
using Serilog.Formatting;

namespace BookSmart.Logging;

/// <summary>
/// Custom Serilog formatter that outputs JSON matching the Python structlog format:
/// {"event": "...", "level": "info", "logger": "...", "timestamp": "ISO8601", ...properties}
/// </summary>
public sealed class StructlogFormatter : ITextFormatter
{
    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull,
    };

    private static readonly HashSet<string> ReservedKeys = new() { "SourceContext", "Event" };

    public void Format(LogEvent logEvent, TextWriter output)
    {
        // Extract "Event" property as the structlog event name.
        // Convention: _log.Information("{@Event}", "rithmic.trade", ...)
        // Falls back to rendered message template if no Event property.
        string eventName;
        if (logEvent.Properties.TryGetValue("Event", out var eventProp))
        {
            eventName = FormatPropertyValue(eventProp)?.ToString() ?? logEvent.RenderMessage();
        }
        else
        {
            eventName = logEvent.RenderMessage();
        }

        var dict = new Dictionary<string, object?>
        {
            ["event"] = eventName,
            ["level"] = MapLevel(logEvent.Level),
            ["timestamp"] = logEvent.Timestamp.UtcDateTime.ToString("O", CultureInfo.InvariantCulture),
        };

        // Extract logger from SourceContext property
        if (logEvent.Properties.TryGetValue("SourceContext", out var sourceContext))
        {
            dict["logger"] = sourceContext.ToString().Trim('"');
        }

        // Add all structured properties as top-level keys (skip reserved)
        foreach (var prop in logEvent.Properties)
        {
            if (ReservedKeys.Contains(prop.Key)) continue;
            dict[ToSnakeCase(prop.Key)] = FormatPropertyValue(prop.Value);
        }

        // Add exception if present
        if (logEvent.Exception != null)
        {
            dict["exception"] = logEvent.Exception.ToString();
        }

        output.Write(JsonSerializer.Serialize(dict, JsonOptions));
        output.WriteLine();
    }

    private static string MapLevel(LogEventLevel level) => level switch
    {
        LogEventLevel.Verbose => "debug",
        LogEventLevel.Debug => "debug",
        LogEventLevel.Information => "info",
        LogEventLevel.Warning => "warning",
        LogEventLevel.Error => "error",
        LogEventLevel.Fatal => "critical",
        _ => "info"
    };

    private static object? FormatPropertyValue(LogEventPropertyValue value)
    {
        return value switch
        {
            ScalarValue sv => sv.Value,
            SequenceValue seq => seq.Elements.Select(FormatPropertyValue).ToList(),
            StructureValue str => str.Properties.ToDictionary(p => ToSnakeCase(p.Name), p => FormatPropertyValue(p.Value)),
            DictionaryValue dv => dv.Elements.ToDictionary(
                kvp => kvp.Key.Value?.ToString() ?? "",
                kvp => FormatPropertyValue(kvp.Value)),
            _ => value.ToString().Trim('"')
        };
    }

    private static string ToSnakeCase(string input)
    {
        if (string.IsNullOrEmpty(input)) return input;

        var result = new System.Text.StringBuilder();
        for (var i = 0; i < input.Length; i++)
        {
            var c = input[i];
            if (char.IsUpper(c))
            {
                if (i > 0) result.Append('_');
                result.Append(char.ToLowerInvariant(c));
            }
            else
            {
                result.Append(c);
            }
        }
        return result.ToString();
    }
}
