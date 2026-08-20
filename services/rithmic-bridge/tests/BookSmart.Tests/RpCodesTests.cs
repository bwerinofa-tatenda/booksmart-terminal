using BookSmart.Rithmic;
using Google.Protobuf.Collections;
using Xunit;

namespace BookSmart.Tests;

/// <summary>
/// Tests for the rp_code element semantics: membership must match a whole repeated
/// element, never a substring of the joined codes.
/// </summary>
public sealed class RpCodesTests
{
    private static RepeatedField<string> Codes(params string[] codes)
    {
        var rf = new RepeatedField<string>();
        rf.Add(codes);
        return rf;
    }

    [Theory]
    [InlineData("0", true)]     // exact success element
    [InlineData("10", false)]   // contains '0' as substring but is NOT success
    [InlineData("1006", false)] // expiration-missing rejection
    [InlineData("1011", false)] // another rejection code
    public void IsSuccess_MatchesWholeElementOnly(string code, bool expected)
    {
        Assert.Equal(expected, RpCodes.IsSuccess(Codes(code)));
    }

    [Fact]
    public void IsSuccess_TrueWhenSuccessElementPresentAmongOthers()
    {
        Assert.True(RpCodes.IsSuccess(Codes("1006", "0")));
    }

    [Theory]
    [InlineData("7", true)]   // maintenance
    [InlineData("17", false)] // front-month code containing '7' is NOT maintenance
    [InlineData("70", false)]
    public void IsMaintenance_MatchesWholeElementOnly(string code, bool expected)
    {
        Assert.Equal(expected, RpCodes.IsMaintenance(Codes(code)));
    }

    [Theory]
    [InlineData("13", true)]  // HISTORY_PLANT busy
    [InlineData("130", false)]
    [InlineData("1", false)]
    public void IsHistoryPlantBusy_MatchesWholeElementOnly(string code, bool expected)
    {
        Assert.Equal(expected, RpCodes.IsHistoryPlantBusy(Codes(code)));
    }

    [Theory]
    [InlineData("14", true)]   // plant refused the request itself
    [InlineData("140", false)]
    [InlineData("1", false)]
    [InlineData("4", false)]
    [InlineData("1006", false)] // symbol-level rejection, not a plant refusal
    public void IsUnknownRequest_MatchesWholeElementOnly(string code, bool expected)
    {
        Assert.Equal(expected, RpCodes.IsUnknownRequest(Codes(code)));
    }
}
