//! The Watcher's clock arithmetic and boundary scheduler, ported.

use chrono::{Local, NaiveDateTime, NaiveTime, Timelike};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Duration;

pub const MIN_INTERVAL_MINUTES: u32 = 1;
pub const MAX_INTERVAL_MINUTES: u32 = 720;
pub const DEFAULT_INTERVAL_MINUTES: u32 = 30;
pub const LATE_WARNING_SECONDS: f64 = 90.0;

pub fn normalize_interval(minutes: u32) -> u32 {
    minutes.clamp(MIN_INTERVAL_MINUTES, MAX_INTERVAL_MINUTES)
}

/// Bell times sit on multiples of the interval since midnight, so the default
/// of 30 yields 13:30, 14:00, 14:30 and so on.
pub fn next_boundary(moment: NaiveDateTime, interval_minutes: u32) -> Option<NaiveDateTime> {
    let interval = i64::from(normalize_interval(interval_minutes));
    let base = moment.date().and_hms_opt(moment.hour(), moment.minute(), 0)?;
    let remainder = (i64::from(base.hour()) * 60 + i64::from(base.minute())) % interval;
    let mut candidate = base + chrono::Duration::minutes(interval - remainder);
    while candidate <= moment {
        candidate += chrono::Duration::minutes(interval);
    }
    Some(candidate)
}

pub fn previous_boundary(moment: NaiveDateTime, interval_minutes: u32) -> Option<NaiveDateTime> {
    let interval = i64::from(normalize_interval(interval_minutes));
    let base = moment.date().and_hms_opt(moment.hour(), moment.minute(), 0)?;
    let remainder = (i64::from(base.hour()) * 60 + i64::from(base.minute())) % interval;
    let mut candidate = base - chrono::Duration::minutes(remainder);
    while candidate > moment {
        candidate -= chrono::Duration::minutes(interval);
    }
    Some(candidate)
}

pub fn seconds_until(moment: NaiveDateTime, interval_minutes: u32) -> Option<f64> {
    let next = next_boundary(moment, interval_minutes)?;
    Some((next - moment).num_milliseconds() as f64 / 1000.0)
}

/// Renders a duration as MM:SS (or H:MM:SS past an hour).
pub fn format_countdown(seconds: f64) -> String {
    let total = seconds.round().max(0.0) as u64;
    let hours = total / 3600;
    let rest = total % 3600;
    let minutes = rest / 60;
    let secs = rest % 60;
    if hours > 0 {
        format!("{hours}:{minutes:02}:{secs:02}")
    } else {
        format!("{minutes:02}:{secs:02}")
    }
}

/// Parses a 24-hour HH:MM string, None when unusable.
pub fn parse_hhmm(text: &str) -> Option<NaiveTime> {
    let cleaned = text.trim().replace('.', ":");
    let mut parts = cleaned.split(':');
    let hour = parts.next()?;
    let minute = parts.next()?;
    if parts.next().is_some() {
        return None;
    }
    let hour: u32 = hour.parse().ok()?;
    let minute: u32 = minute.parse().ok()?;
    if hour > 23 || minute > 59 {
        return None;
    }
    NaiveTime::from_hms_opt(hour, minute, 0)
}

pub fn format_hhmm(moment: NaiveTime) -> String {
    format!("{:02}:{:02}", moment.hour(), moment.minute())
}

/// True when the moment sits inside the quiet window. A window whose end is
/// earlier than its start spans midnight, e.g. 22:00 -> 07:00; an empty window
/// is treated as never quiet.
pub fn in_quiet_hours(moment: NaiveTime, start: NaiveTime, end: NaiveTime) -> bool {
    if start == end {
        return false;
    }
    if start < end {
        return start <= moment && moment < end;
    }
    moment >= start || moment < end
}

pub fn describe_interval(interval_minutes: u32) -> String {
    let interval = normalize_interval(interval_minutes);
    if interval == 30 {
        return "on the hour and half hour".to_string();
    }
    if interval == 60 {
        return "on the hour".to_string();
    }
    if interval % 60 == 0 {
        return format!("every {} hours on the hour", interval / 60);
    }
    format!("every {interval} minutes")
}

pub fn preview_boundaries(
    moment: NaiveDateTime,
    interval_minutes: u32,
    count: usize,
) -> Option<Vec<NaiveDateTime>> {
    let mut cursor = moment;
    let mut upcoming = Vec::with_capacity(count.max(1));
    for _ in 0..count.max(1) {
        cursor = next_boundary(cursor, interval_minutes)?;
        upcoming.push(cursor);
    }
    Some(upcoming)
}

// --- the due handling -----------------------------------------------------

pub const DEFAULT_QUIET_START: NaiveTime = NaiveTime::from_hms_opt(22, 0, 0).unwrap();
pub const DEFAULT_QUIET_END: NaiveTime = NaiveTime::from_hms_opt(7, 0, 0).unwrap();

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum DueOutcome {
    Play,
    Skip,
    Muted,
    Quiet,
}

/// What a due bell does: skip is checked before mute, mute before quiet, the
/// Watcher's order.
pub fn decide_due(
    skip_requested: bool,
    muted: bool,
    quiet_until: Option<&str>,
) -> DueOutcome {
    if skip_requested {
        return DueOutcome::Skip;
    }
    if muted {
        return DueOutcome::Muted;
    }
    if quiet_until.is_some() {
        return DueOutcome::Quiet;
    }
    DueOutcome::Play
}

/// True when the due is late past the note threshold.
pub fn late_note(moment: NaiveDateTime, late_seconds: f64) -> Option<String> {
    if late_seconds <= LATE_WARNING_SECONDS {
        return None;
    }
    Some(format!(
        "the {} chime is {:.0} min late - the app was not running then",
        format_hhmm(moment.time()),
        late_seconds / 60.0
    ))
}

/// What the delay before the chime says when bells went by unannounced.
pub fn missed_note(missed: u32) -> Option<String> {
    if missed == 0 {
        return None;
    }
    Some(format!(
        "{missed} chime(s) passed while the app was not watching (sleep or standby)"
    ))
}

fn fold_line(notes: Vec<Option<String>>, core: String) -> String {
    let mut line = String::new();
    for note in notes.into_iter().flatten() {
        if !line.is_empty() {
            line.push_str("; ");
        }
        line.push_str(&note);
    }
    if line.is_empty() {
        core
    } else {
        line.push_str("; ");
        line.push_str(&core);
        line
    }
}

/// The one line a due bell leaves behind, with the missed and late notes
/// folded in ahead of the action.
pub fn due_line(
    moment: NaiveDateTime,
    missed: u32,
    late_seconds: f64,
    outcome: DueOutcome,
    description: Option<&str>,
    quiet_until: Option<&str>,
) -> String {
    let clock = format_hhmm(moment.time());
    let core = match outcome {
        DueOutcome::Skip => format!("skipped the {clock} chime (Skip next was ticked)"),
        DueOutcome::Muted => format!("{clock} chime muted"),
        DueOutcome::Quiet => format!(
            "{clock} chime suppressed - quiet hours until {}",
            quiet_until.unwrap_or("07:00")
        ),
        DueOutcome::Play => match description {
            None => format!("{clock} chime played"),
            Some(description) => format!("{clock} chime played - {description}"),
        },
    };
    let missed = missed_note(missed);
    let late = late_note(moment, late_seconds);
    fold_line(vec![missed, late], core)
}

// --- the scheduler --------------------------------------------------------

/// What the scheduler calls every time a bell time on the grid is reached.
pub trait OnDue: Send + Sync {
    fn on_due(&self, due: NaiveDateTime, missed: u32, late_seconds: f64);
}

impl<T> OnDue for Arc<T>
where
    T: OnDue + ?Sized,
{
    fn on_due(&self, due: NaiveDateTime, missed: u32, late_seconds: f64) {
        (**self).on_due(due, missed, late_seconds)
    }
}

/// Where the scheduler reads the interval, so a changed setting rebuilds mid-run.
pub trait IntervalSource {
    fn interval(&self) -> u32;
}

struct Grid {
    interval_minutes: u32,
    previous_due: Option<NaiveDateTime>,
    next_at: Option<NaiveDateTime>,
}

/// Calls the callback every time a bell time on the grid is reached. All the
/// logic sits in `step`, which receives the current time, so behaviour can be
/// checked without real waiting; the chime thread sleep-polls `step`.
pub struct Scheduler<S, C> {
    source: S,
    on_due: C,
    poll: Duration,
    grid: Mutex<Grid>,
    stopped: AtomicBool,
}

impl<S, C> Scheduler<S, C>
where
    S: IntervalSource,
    C: OnDue,
{
    pub fn new(on_due: C, source: S) -> Self {
        let interval = normalize_interval(source.interval());
        Self {
            source,
            on_due,
            poll: Duration::from_millis(200),
            grid: Mutex::new(Grid {
                interval_minutes: interval,
                previous_due: None,
                next_at: None,
            }),
            stopped: AtomicBool::new(false),
        }
    }

    pub fn with_poll(mut self, poll: Duration) -> Self {
        self.poll = poll.max(Duration::from_millis(20));
        self
    }

    /// Wall-clock time of the next bell, None until the first step.
    pub fn next_at(&self) -> Option<NaiveDateTime> {
        self.grid.lock().unwrap().next_at
    }

    /// The interval the current schedule grid is built on.
    pub fn interval_minutes(&self) -> u32 {
        self.grid.lock().unwrap().interval_minutes
    }

    /// Seconds until the next bell, None before the first step.
    pub fn seconds_to_next(&self, now: NaiveDateTime) -> Option<f64> {
        let next = self.next_at()?;
        Some((next - now).num_milliseconds() as f64 / 1000.0)
    }

    /// Advances the schedule to `now`, firing the callback if a bell is due.
    /// When the machine slept for longer than one interval, the callback
    /// receives the most recent bell time with the count of bells that went by
    /// unannounced and the lateness.
    pub fn step(&self, now: NaiveDateTime) {
        let fire = {
            let mut grid = self.grid.lock().unwrap();
            let interval = normalize_interval(self.source.interval());
            if grid.next_at.is_none() {
                grid.interval_minutes = interval;
                grid.next_at = next_boundary(now, interval);
                return;
            }
            if interval != grid.interval_minutes {
                grid.interval_minutes = interval;
                grid.previous_due = None;
                grid.next_at = next_boundary(now, interval);
                return;
            }
            let armed = match grid.next_at {
                Some(armed) if armed > now => return,
                Some(armed) => armed,
                None => return,
            };
            let due = previous_boundary(now, interval).unwrap_or(armed);
            let missed = grid
                .previous_due
                .map(|previous| {
                    let slots = ((due - previous).num_milliseconds() as f64
                        / (f64::from(interval) * 60_000.0))
                        .round() as i64;
                    ((slots - 1).max(0)) as u32
                })
                .unwrap_or(0);
            grid.previous_due = Some(due);
            grid.next_at = next_boundary(now, interval);
            let late = (now - due).num_milliseconds() as f64 / 1000.0;
            Some((due, missed, late))
        };
        if let Some((due, missed, late)) = fire {
            // A failing callback must not kill the schedule, as the Watcher's
            // try/except around on_due does.
            let _ = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
                self.on_due.on_due(due, missed, late);
            }));
        }
    }

    /// Runs the polling loop until `stop`.
    pub fn run(self: Arc<Self>) {
        while !self.stopped.load(Ordering::SeqCst) {
            self.step(Local::now().naive_local());
            std::thread::sleep(self.poll);
        }
    }

    pub fn stop(&self) {
        self.stopped.store(true, Ordering::SeqCst);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use chrono::{NaiveDate, NaiveDateTime, NaiveTime};
    use std::sync::atomic::{AtomicU32, Ordering};
    use std::sync::{Arc, Mutex};

    /// Builds a local wall-clock moment; the Watcher's model is naive wall time.
    fn at(y: i32, m: u32, d: u32, h: u32, min: u32, s: u32) -> NaiveDateTime {
        NaiveDate::from_ymd_opt(y, m, d)
            .expect("a valid test date")
            .and_hms_opt(h, min, s)
            .expect("a valid test time")
    }

    fn hm(hour: u32, minute: u32) -> NaiveTime {
        NaiveTime::from_hms_opt(hour, minute, 0).expect("a valid test time")
    }

    struct Hm {
        calls: Mutex<Vec<(NaiveDateTime, u32, f64)>>,
    }

    impl OnDue for Hm {
        fn on_due(&self, due: NaiveDateTime, missed: u32, late_seconds: f64) {
            self.calls.lock().unwrap().push((due, missed, late_seconds));
        }
    }

    struct FixedSource(u32);

    impl IntervalSource for FixedSource {
        fn interval(&self) -> u32 {
            self.0
        }
    }

    #[derive(Clone)]
    struct Holder(Arc<AtomicU32>);

    impl Holder {
        fn new(interval: u32) -> Self {
            Self(Arc::new(AtomicU32::new(interval)))
        }

        fn set(&self, interval: u32) {
            self.0.store(interval, Ordering::SeqCst);
        }
    }

    impl IntervalSource for Holder {
        fn interval(&self) -> u32 {
            self.0.load(Ordering::SeqCst)
        }
    }

    /// One test scheduler plus the recorder it calls.
    fn schedule(interval: u32) -> (Arc<Hm>, Scheduler<FixedSource, Arc<Hm>>) {
        let recorder = Arc::new(Hm::default());
        (
            recorder.clone(),
            Scheduler::new(recorder, FixedSource(interval)),
        )
    }

    fn schedule_with(holder: Holder) -> (Arc<Hm>, Scheduler<Holder, Arc<Hm>>) {
        let recorder = Arc::new(Hm::default());
        (recorder.clone(), Scheduler::new(recorder, holder))
    }

    // --- the grid -----------------------------------------------------------

    #[test]
    fn default_interval_is_half_an_hour() {
        assert_eq!(DEFAULT_INTERVAL_MINUTES, 30);
    }

    #[test]
    fn next_boundary_uses_the_hour_and_half_hour() {
        for (now, expected) in [
            (at(2026, 9, 28, 13, 59, 59), at(2026, 9, 28, 14, 0, 0)),
            (at(2026, 9, 28, 14, 0, 0), at(2026, 9, 28, 14, 30, 0)),
            (at(2026, 9, 28, 14, 29, 59), at(2026, 9, 28, 14, 30, 0)),
            (at(2026, 9, 28, 14, 30, 0), at(2026, 9, 28, 15, 0, 0)),
            (at(2026, 9, 28, 14, 31, 0), at(2026, 9, 28, 15, 0, 0)),
            (at(2026, 9, 28, 23, 45, 0), at(2026, 9, 29, 0, 0, 0)),
        ] {
            assert_eq!(next_boundary(now, 30).unwrap(), expected, "now {now}");
        }
    }

    #[test]
    fn next_boundary_other_intervals() {
        for (interval, now, expected) in [
            (15, at(2026, 9, 28, 14, 7, 0), at(2026, 9, 28, 14, 15, 0)),
            (15, at(2026, 9, 28, 14, 44, 0), at(2026, 9, 28, 14, 45, 0)),
            (20, at(2026, 9, 28, 14, 5, 0), at(2026, 9, 28, 14, 20, 0)),
            (20, at(2026, 9, 28, 14, 41, 0), at(2026, 9, 28, 15, 0, 0)),
            (60, at(2026, 9, 28, 14, 0, 0), at(2026, 9, 28, 15, 0, 0)),
            (60, at(2026, 9, 28, 14, 59, 59), at(2026, 9, 28, 15, 0, 0)),
        ] {
            assert_eq!(next_boundary(now, interval).unwrap(), expected, "now {now}");
        }
    }

    #[test]
    fn previous_boundary_on_the_grid() {
        for (now, expected) in [
            (at(2026, 9, 28, 14, 0, 0), at(2026, 9, 28, 14, 0, 0)),
            (at(2026, 9, 28, 14, 29, 30), at(2026, 9, 28, 14, 0, 0)),
            (at(2026, 9, 28, 14, 30, 0), at(2026, 9, 28, 14, 30, 0)),
            (at(2026, 9, 28, 0, 5, 0), at(2026, 9, 28, 0, 0, 0)),
        ] {
            assert_eq!(previous_boundary(now, 30).unwrap(), expected, "now {now}");
        }
    }

    #[test]
    fn seconds_until_counts_down_to_the_next_bell() {
        let now = at(2026, 9, 28, 14, 25, 30);
        let until = seconds_until(now, 30).expect("a next bell exists");

        assert!(
            (until - 270.0).abs() < 1.0,
            "14:25:30 is 270 s from the half hour, got {until}"
        );
    }

    #[test]
    fn preview_boundaries_lists_the_next_three() {
        let moments = preview_boundaries(at(2026, 9, 28, 14, 7, 0), 30, 3).unwrap();
        let shown: Vec<String> = moments.iter().map(|m| format_hhmm(m.time())).collect();
        assert_eq!(shown, ["14:30", "15:00", "15:30"]);
    }

    #[test]
    fn preview_boundaries_respects_other_intervals() {
        let moments = preview_boundaries(at(2026, 9, 28, 14, 7, 0), 15, 2).unwrap();
        let shown: Vec<String> = moments.iter().map(|m| format_hhmm(m.time())).collect();
        assert_eq!(shown, ["14:15", "14:30"]);
    }

    #[test]
    fn normalize_interval_clamps_into_range() {
        assert_eq!(normalize_interval(30), 30);
        assert_eq!(normalize_interval(0), 1);
        assert_eq!(normalize_interval(1000), MAX_INTERVAL_MINUTES);
        assert_eq!(normalize_interval(u32::MAX), MAX_INTERVAL_MINUTES);
    }

    #[test]
    fn format_countdown_wording() {
        for (seconds, expected) in [
            (0.0, "00:00"),
            (59.4, "00:59"),
            (270.0, "04:30"),
            (1799.0, "29:59"),
            (3600.0, "1:00:00"),
            (14_400.0, "4:00:00"),
            (-12.0, "00:00"),
        ] {
            assert_eq!(format_countdown(seconds), expected, "seconds {seconds}");
        }
    }

    #[test]
    fn parse_hhmm_reads_the_watcher_formats() {
        assert_eq!(parse_hhmm("22:00"), Some(hm(22, 0)));
        assert_eq!(parse_hhmm("7:05"), Some(hm(7, 5)));
        assert_eq!(parse_hhmm(" 06:30 "), Some(hm(6, 30)));
        assert_eq!(parse_hhmm("22.00"), Some(hm(22, 0)));
        assert_eq!(parse_hhmm("24:00"), None);
        assert_eq!(parse_hhmm("12:60"), None);
        assert_eq!(parse_hhmm("noon"), None);
        assert_eq!(parse_hhmm(""), None);
    }

    #[test]
    fn format_hhmm_pads_the_hour() {
        assert_eq!(format_hhmm(hm(7, 5)), "07:05");
    }

    #[test]
    fn quiet_hours_span_midnight() {
        for (moment, expected) in [
            (hm(23, 30), true),
            (hm(6, 59), true),
            (hm(7, 0), false),
            (hm(12, 0), false),
            (hm(21, 59), false),
            (hm(22, 0), true),
        ] {
            assert_eq!(in_quiet_hours(moment, hm(22, 0), hm(7, 0)), expected);
        }
    }

    #[test]
    fn quiet_hours_same_day_window() {
        for (moment, expected) in [
            (hm(9, 0), true),
            (hm(16, 59), true),
            (hm(17, 0), false),
            (hm(8, 59), false),
        ] {
            assert_eq!(in_quiet_hours(moment, hm(9, 0), hm(17, 0)), expected);
        }
    }

    #[test]
    fn quiet_hours_empty_window_is_never_quiet() {
        assert!(!in_quiet_hours(hm(10, 0), hm(10, 0), hm(10, 0)));
    }

    #[test]
    fn describe_interval_wording() {
        for (interval, expected) in [
            (30, "on the hour and half hour"),
            (60, "on the hour"),
            (120, "every 2 hours on the hour"),
            (45, "every 45 minutes"),
            (1, "every 1 minutes"),
        ] {
            assert_eq!(describe_interval(interval), expected);
        }
    }

    // --- the scheduler ------------------------------------------------------

    impl Default for Hm {
        fn default() -> Self {
            Self {
                calls: Mutex::new(Vec::new()),
            }
        }
    }

    #[test]
    fn first_step_only_arms_the_grid() {
        let (_recorded, schedule) = schedule(30);

        schedule.step(at(2026, 9, 28, 14, 7, 0));

        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 14, 30, 0)));
        assert_eq!(schedule.interval_minutes(), 30);
    }

    #[test]
    fn step_fires_once_the_bell_time_arrives() {
        let (recorded, schedule) = schedule(30);
        schedule.step(at(2026, 9, 28, 14, 7, 0));

        schedule.step(at(2026, 9, 28, 14, 30, 0));

        let fired = recorded.calls.lock().unwrap();
        assert_eq!(fired.len(), 1, "exactly one call: {fired:?}");
        assert_eq!(fired[0].0, at(2026, 9, 28, 14, 30, 0));
        assert_eq!(fired[0].1, 0, "nothing was missed");
        assert!(
            fired[0].2.abs() < 1.0,
            "the call sits on the moment itself: {:?}",
            fired[0].2
        );
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 15, 0, 0)));
    }

    #[test]
    fn the_same_moment_never_fires_twice() {
        let (recorded, schedule) = schedule(30);
        schedule.step(at(2026, 9, 28, 14, 7, 0));
        let moment = at(2026, 9, 28, 14, 30, 0);

        schedule.step(moment);
        schedule.step(moment);

        assert_eq!(recorded.calls.lock().unwrap().len(), 1);
    }

    #[test]
    fn a_long_gap_reports_the_late_call_and_the_missed_bells() {
        let (recorded, schedule) = schedule(30);
        schedule.step(at(2026, 9, 28, 13, 59, 0));
        schedule.step(at(2026, 9, 28, 14, 0, 0));

        schedule.step(at(2026, 9, 28, 16, 15, 0));

        let fired = recorded.calls.lock().unwrap();
        assert_eq!(fired.len(), 2, "{fired:?}");
        assert_eq!(fired[1].0, at(2026, 9, 28, 16, 0, 0), "the newest bell time");
        assert_eq!(fired[1].1, 3, "14:30, 15:00 and 15:30 went by unannounced");
        assert!(
            (fired[1].2 - 900.0).abs() < 1.0,
            "the 16:00 bell announced 15 min late: {:?}",
            fired[1].2
        );
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 16, 30, 0)));
    }

    #[test]
    fn waking_up_late_chimes_for_the_latest_bell_time() {
        let (recorded, schedule) = schedule(30);
        schedule.step(at(2026, 9, 28, 14, 7, 0));

        schedule.step(at(2026, 9, 28, 15, 20, 0));

        let fired = recorded.calls.lock().unwrap();
        assert_eq!(
            fired[0].0,
            at(2026, 9, 28, 15, 0, 0),
            "the newest bell, not the stale one"
        );
        assert_eq!(fired[0].1, 0, "no bell went by unannounced before this one");
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 15, 30, 0)));
    }

    #[test]
    fn changing_the_interval_rebuilds_the_grid() {
        let holder = Holder::new(30);
        let (recorded, schedule) = schedule_with(holder.clone());
        schedule.step(at(2026, 9, 28, 14, 7, 0));
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 14, 30, 0)));

        holder.set(15);
        schedule.step(at(2026, 9, 28, 14, 8, 0));

        assert!(
            recorded.calls.lock().unwrap().is_empty(),
            "rebuilding the grid fires nothing"
        );
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 14, 15, 0)));

        schedule.step(at(2026, 9, 28, 14, 15, 0));
        let fired = recorded.calls.lock().unwrap();
        assert_eq!(fired.len(), 1, "{fired:?}");
        assert_eq!(fired[0].0, at(2026, 9, 28, 14, 15, 0));
        assert_eq!(fired[0].1, 0);
    }

    #[test]
    fn a_skipped_slot_is_not_replayed_after_a_longer_interval() {
        let holder = Holder::new(30);
        let (recorded, schedule) = schedule_with(holder.clone());
        schedule.step(at(2026, 9, 28, 14, 7, 0));

        holder.set(60);
        schedule.step(at(2026, 9, 28, 14, 8, 0));
        schedule.step(at(2026, 9, 28, 14, 30, 0));

        assert!(
            recorded.calls.lock().unwrap().is_empty(),
            "14:30 is behind the new grid, so nothing fires"
        );
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 15, 0, 0)));
    }

    #[test]
    fn a_failing_callback_does_not_break_the_schedule() {
        struct Exploding {
            calls: Mutex<Vec<NaiveDateTime>>,
        }
        impl OnDue for Exploding {
            fn on_due(&self, due: NaiveDateTime, _missed: u32, _late_seconds: f64) {
                self.calls.lock().unwrap().push(due);
                panic!("boo");
            }
        }
        let exploder = Arc::new(Exploding {
            calls: Mutex::new(Vec::new()),
        });
        let schedule = Scheduler::new(exploder.clone(), FixedSource(30));
        schedule.step(at(2026, 9, 28, 14, 7, 0));

        // The chime thread runs step on its own loop and treats a panic in the
        // callback the way the Watcher does: logged, and the schedule keeps going.
        let caught = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            schedule.step(at(2026, 9, 28, 14, 30, 0));
        }));
        assert!(caught.is_ok(), "step must survive a failing callback");
        assert_eq!(
            exploder.calls.lock().unwrap().as_slice(),
            [at(2026, 9, 28, 14, 30, 0)]
        );
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 15, 0, 0)));
    }

    #[test]
    fn seconds_to_next_is_unknown_before_the_first_step() {
        let (_recorded, schedule) = schedule(30);
        assert!(
            schedule
                .seconds_to_next(at(2026, 9, 28, 14, 0, 0))
                .is_none()
        );

        schedule.step(at(2026, 9, 28, 14, 7, 0));

        let to_next = schedule
            .seconds_to_next(at(2026, 9, 28, 14, 27, 0))
            .expect("the grid is armed");
        assert!(
            (to_next - 180.0).abs() < 1.0,
            "14:27 is 180 s from the half hour, got {to_next}"
        );
    }

    // --- the due handling ---------------------------------------------------

    fn due(h: u32, min: u32) -> NaiveDateTime {
        at(2026, 9, 28, h, min, 0)
    }

    #[test]
    fn skip_next_skips_even_under_mute() {
        assert_eq!(
            decide_due(true, true, None),
            DueOutcome::Skip,
            "skip is checked before mute, as the Watcher does"
        );
    }

    #[test]
    fn mute_governs_before_quiet() {
        assert_eq!(decide_due(false, true, Some("07:00")), DueOutcome::Muted);
    }

    #[test]
    fn quiet_suppresses_when_nothing_else_stops_the_bell() {
        assert_eq!(decide_due(false, false, Some("07:00")), DueOutcome::Quiet);
    }

    #[test]
    fn an_open_clock_plays() {
        assert_eq!(decide_due(false, false, None), DueOutcome::Play);
    }

    #[test]
    fn the_skip_line_is_the_watcher_wording() {
        assert_eq!(
            due_line(due(14, 30), 0, 0.0, DueOutcome::Skip, None, None),
            "skipped the 14:30 chime (Skip next was ticked)"
        );
    }

    #[test]
    fn the_muted_line_is_the_watcher_wording() {
        assert_eq!(
            due_line(due(14, 30), 0, 0.0, DueOutcome::Muted, None, None),
            "14:30 chime muted"
        );
    }

    #[test]
    fn the_quiet_line_names_the_end() {
        assert_eq!(
            due_line(due(23, 30), 0, 0.0, DueOutcome::Quiet, None, Some("07:00")),
            "23:30 chime suppressed - quiet hours until 07:00"
        );
    }

    #[test]
    fn the_played_line_carries_the_description() {
        assert_eq!(
            due_line(
                due(14, 30),
                0,
                0.0,
                DueOutcome::Play,
                Some("Bell (single strike), sine (soft), volume 46%"),
                None
            ),
            "14:30 chime played - Bell (single strike), sine (soft), volume 46%"
        );
    }

    #[test]
    fn the_missed_and_late_notes_fold_into_the_one_line() {
        let line = due_line(
            due(16, 0),
            3,
            900.0,
            DueOutcome::Play,
            Some("Bell (single strike)"),
            None,
        );
        assert_eq!(
            line,
            "3 chime(s) passed while the app was not watching (sleep or standby); the 16:00 chime is 15 min late - the app was not running then; 16:00 chime played - Bell (single strike)"
        );
    }

    #[test]
    fn a_small_late_gap_carries_no_note() {
        assert_eq!(late_note(due(14, 30), 90.0), None, "exactly 90 s is on time enough");
        assert_eq!(late_note(due(14, 30), 60.0), None);
        assert_eq!(
            late_note(due(16, 0), 900.0),
            Some("the 16:00 chime is 15 min late - the app was not running then".to_string())
        );
    }

    #[test]
    fn a_missed_count_names_what_went_by() {
        assert_eq!(missed_note(0), None);
        assert_eq!(
            missed_note(3),
            Some("3 chime(s) passed while the app was not watching (sleep or standby)".to_string())
        );
    }

    #[test]
    fn the_default_quiet_window_matches_the_watcher() {
        assert_eq!(DEFAULT_QUIET_START, hm(22, 0));
        assert_eq!(DEFAULT_QUIET_END, hm(7, 0));
    }
}
