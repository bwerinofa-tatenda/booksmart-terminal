# The market week, for the host-side watchdog.
#
# Dot-sourced by docker_autoheal.ps1 and by its tests. It defines one function
# and does nothing else, so dot-sourcing has no side effects and no output.
#
# It is its own file because the gate that consumes it cannot be driven end to
# end. Reaching that gate needs the Docker engine unresponsive AND Docker
# Desktop still running at the same moment, which no dry run can manufacture, so
# a test there would pass or fail according to what the engine happened to be
# doing while it ran. Split out, the predicate is testable on its boundaries and
# an AST guard pins the wiring.

function Test-MarketClosed {
    <#
    .SYNOPSIS
    True while GC, ES and NQ are shut for the week.

    .DESCRIPTION
    The window is Friday 21:00Z to Sunday 21:00Z, and both ends are chosen.

    The open end is the CME weekly close, 16:00 CT, NOT local midnight. This
    host runs UTC+2 with no daylight saving, so a calendar weekend would open
    the window at 22:00Z on Friday, a full hour after the tape had already
    stopped. The confirmation was direct: the newest row in public.trades and
    in public.minute_bars is 2026-08-14 21:00:00+00 for all three products.

    The closing end is deliberately an hour early. Globex reopens Sunday at
    22:00Z, and handing recovery back on that exact minute leaves no margin at
    the one moment a memory-driven wedge is most likely, which is first load
    after roughly 49 idle hours. The hour of margin is the whole reason this
    reads 21 rather than 22.

    CME's boundary shifts by an hour with US daylight saving. This host's never
    does, so the two drift apart for the few weeks the calendars disagree. The
    drift is absorbed by the same margin: the worst case moves the reopen to
    23:00Z, which is inside the window this already declines, and the recovery
    simply comes back an hour earlier than it strictly had to.

    Holidays are not covered. CME holiday closures make a day-of-week rule
    wrong a handful of times a year, and the products' holiday calendar lives
    Python-side with no PowerShell equivalent. The error runs the safe way
    round: on a holiday this returns false, so a wedge is still recovered.

    .PARAMETER UtcNow
    A UTC timestamp. Only DayOfWeek and Hour are read, so a caller that passes
    a LOCAL time gets a window shifted by its own offset and no error at all.
    #>
    param([Parameter(Mandatory = $true)][datetime]$UtcNow)

    $day = $UtcNow.DayOfWeek
    if ($day -eq [System.DayOfWeek]::Friday)   { return ($UtcNow.Hour -ge 21) }
    if ($day -eq [System.DayOfWeek]::Saturday) { return $true }
    if ($day -eq [System.DayOfWeek]::Sunday)   { return ($UtcNow.Hour -lt 21) }
    return $false
}
