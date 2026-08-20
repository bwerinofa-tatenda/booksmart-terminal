using Google.Protobuf.Collections;

namespace BookSmart.Rithmic;

/// <summary>
/// Rithmic rp_code semantics on the repeated rp_code field. Codes arrive as
/// separate repeated ELEMENTS ("0" = success, "7" = maintenance, "13" =
/// HISTORY_PLANT capacity denial) — NOT as one joined string. Membership must
/// therefore be an element match: joining first and substring-matching
/// misclassifies e.g. "1006"/"1011" as success (they contain '0') or a
/// front-month "17" as maintenance (it contains '7').
/// </summary>
public static class RpCodes
{
    /// <summary>True iff the response carries the exact success element "0".</summary>
    public static bool IsSuccess(RepeatedField<string> rpCode) => rpCode.Contains("0");

    /// <summary>True iff the response carries the exact maintenance element "7".</summary>
    public static bool IsMaintenance(RepeatedField<string> rpCode) => rpCode.Any(c => c == "7");

    /// <summary>True iff the response carries the exact HISTORY_PLANT-busy element "13".</summary>
    public static bool IsHistoryPlantBusy(RepeatedField<string> rpCode) => rpCode.Any(c => c == "13");

    /// <summary>
    /// True iff the response carries the exact "unknown request" element "14".
    /// The plant refused the request itself on a socket that connected,
    /// authenticated and stayed up, so it is a property of the gateway rather
    /// than of the symbol asked for. Symbol-level rejections carry their own
    /// codes ("1006" expiration missing, "1011"), which is what makes this a
    /// usable discriminator on a response that names no symbol.
    /// </summary>
    public static bool IsUnknownRequest(RepeatedField<string> rpCode) => rpCode.Any(c => c == "14");
}
